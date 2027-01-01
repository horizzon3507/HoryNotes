#!/usr/bin/env python3
"""HoryNotes: a tiny, dark, floating quick-note for Linux."""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import zipfile
from datetime import datetime
from threading import Event, Thread
from typing import Callable, Optional

from PyQt6.QtCore import (
    QPoint,
    QRect,
    QRectF,
    QEasingCurve,
    QLocale,
    QPropertyAnimation,
    QSize,
    Qt,
    QSettings,
    QTimer,
    QObject,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QKeySequence,
    QAction,
    QActionGroup,
    QFontDatabase,
    QIcon,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QShortcut,
)
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QScrollArea,
    QSlider,
    QStackedLayout,
    QTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
    QSizePolicy,
    QMessageBox,
    QMenu,
)


APP_NAME = "HoryNotes"
APP_VERSION = "0.5"
ORGANIZATION = "HoryHours"  # Keep existing QSettings data under its original vendor name.
SETTINGS_APP_NAME = "HoryHours Notes"
APP_ICON_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "assets", "HoryNotes-Icon-512.png"
)
# Compact geometry keeps the note present without taking over the desktop.
BUBBLE_SIZE = 52
PANEL_SIZE = QSize(280, 260)
PANEL_MIN_SIZE = QSize(220, 180)
TASKS_VIEW_SIZE = QSize(430, 530)
HISTORY_VIEW_SIZE = QSize(360, 500)
HN_VIEW_SIZE = QSize(420, 480)
PANEL_SIZE_SETTING = "expandedSize"
MATCH_HISTORY_SETTING = "matchHistory"
HN_SESSION_SETTING = "hnSession"
HN_DOCUMENT_FORMAT = "horynotes.hn"
HN_DOCUMENT_VERSION = 3
HISTORY_PAGE_SIZE = 40

# Based on the current task table for The Skeld. Among Us has common, short,
# and long tasks; it does not have an official "medium" category.
SKELD_TASKS = (
    (
        "Longas",
        "6 tarefas em várias etapas",
        (
            ("Alinhar saída do motor", "Motor superior → motor inferior"),
            ("Esvaziar lixo", "Cafeteria ou O2 → Depósito"),
            ("Abastecer motores", "Depósito → motor superior/inferior"),
            ("Inspecionar amostra", "MedBay; aguarde a análise"),
            ("Iniciar reator", "Reator"),
            ("Enviar escaneamento", "MedBay • tarefa visual"),
        ),
    ),
    (
        "Comuns",
        "Todos recebem quando esta categoria está ativa",
        (
            ("Consertar fiação", "3 painéis, na ordem indicada"),
            ("Passar o cartão", "Administração"),
        ),
    ),
    (
        "Curtas",
        "10 tarefas de conclusão rápida",
        (
            ("Calibrar distribuidor", "Elétrica"),
            ("Traçar rota", "Navegação"),
            ("Limpar filtro de O2", "O2"),
            ("Limpar ventilação", "Reator"),
            ("Destruir asteroides", "Armas • tarefa visual"),
            ("Desviar energia", "Elétrica → um dos sistemas"),
            ("Ativar escudos", "Escudos • tarefa visual"),
            ("Estabilizar direção", "Navegação"),
            ("Desbloquear manifolds", "Reator"),
            ("Enviar dados", "um sistema → Administração"),
        ),
    ),
)

SKELD_TASKS_BY_ROOM = (
    ("Administração", "2 tarefas", (("Passar o cartão", "Comum"), ("Enviar dados", "Curta"))),
    ("Armas", "1 tarefa", (("Destruir asteroides", "Curta • visual"),)),
    ("Cafeteria", "1 tarefa", (("Esvaziar lixo", "Longa"),)),
    ("Depósito", "2 tarefas", (("Abastecer motores", "Longa"), ("Esvaziar lixo", "Longa"))),
    ("Elétrica", "2 tarefas", (("Calibrar distribuidor", "Curta"), ("Desviar energia", "Curta"))),
    ("Escudos", "1 tarefa", (("Ativar escudos", "Curta • visual"),)),
    ("MedBay", "2 tarefas", (("Inspecionar amostra", "Longa"), ("Enviar escaneamento", "Longa • visual"))),
    ("Motores", "2 tarefas", (("Alinhar saída do motor", "Longa"), ("Abastecer motores", "Longa"))),
    ("Navegação", "3 tarefas", (("Traçar rota", "Curta"), ("Estabilizar direção", "Curta"), ("Enviar dados", "Curta"))),
    ("O2", "2 tarefas", (("Limpar filtro de O2", "Curta"), ("Esvaziar lixo", "Longa"))),
    ("Reator", "3 tarefas", (("Limpar ventilação", "Curta"), ("Iniciar reator", "Longa"), ("Desbloquear manifolds", "Curta"))),
)


def _task_categories(
    common: tuple[str, ...], short: tuple[str, ...], long: tuple[str, ...]
) -> tuple[tuple[str, str, tuple[tuple[str, str], ...]], ...]:
    return (
        ("Longas", f"{len(long)} tarefas", tuple((task, "") for task in long)),
        ("Comuns", f"{len(common)} tarefas compartilhadas", tuple((task, "") for task in common)),
        ("Curtas", f"{len(short)} tarefas", tuple((task, "") for task in short)),
    )


TASKS_BY_MAP = {
    "The Skeld": SKELD_TASKS,
    "MIRA HQ": _task_categories(
        ("Inserir código de identificação", "Consertar fiação"),
        (
            "Montar artefato", "Comprar bebida", "Traçar rota", "Limpar filtro de O2",
            "Limpar ventilação", "Desviar energia (Laboratório)", "Esvaziar lixo",
            "Abastecer motores", "Medir clima", "Ativar escudos", "Processar dados",
            "Executar diagnóstico", "Organizar amostras", "Desbloquear manifolds",
        ),
        ("Destruir asteroides", "Desviar energia (fora do Laboratório)", "Iniciar reator", "Enviar escaneamento", "Regar plantas"),
    ),
    "Polus": _task_categories(
        ("Consertar fiação", "Inserir chaves", "Escanear cartão de embarque", "Passar o cartão"),
        (
            "Alinhar telescópio", "Traçar rota", "Destruir asteroides", "Esvaziar lixo",
            "Encher recipientes", "Consertar nó climático (CA, MLG)", "Monitorar árvore",
            "Registrar temperatura", "Reparar broca", "Guardar artefatos",
            "Enviar escaneamento", "Desbloquear manifolds",
        ),
        (
            "Consertar nó climático (TB, IRO, PD, GI)", "Abastecer motores",
            "Inspecionar amostra", "Abrir canais de água", "Reiniciar Wi‑Fi",
            "Trocar jarro de água", "Iniciar reator", "Enviar dados",
        ),
    ),
    "The Airship": _task_categories(
        ("Inserir código de identificação", "Consertar fiação"),
        (
            "Limpar banheiro", "Limpar ventilação", "Descontaminar", "Desviar energia",
            "Vestir manequim", "Consertar chuveiro", "Montar hambúrguer", "Pegar toalhas",
            "Polir rubi", "Guardar pistolas", "Guardar rifles", "Organizar registros",
            "Estabilizar direção", "Enviar dados",
        ),
        (
            "Calibrar distribuidor", "Revelar fotos", "Esvaziar lixo", "Abastecer motores",
            "Reiniciar disjuntores", "Rebobinar fitas", "Iniciar ventiladores",
            "Desbloquear cofre", "Enviar dados",
        ),
    ),
    "The Fungle": _task_categories(
        ("Coletar amostras", "Inserir código de identificação", "Trocar peças", "Assar marshmallow"),
        (
            "Montar artefato", "Construir castelo de areia", "Coletar conchas", "Girar gerador",
            "Esvaziar lixo", "Encontrar sinal", "Consertar antena", "Consertar fiação",
            "Levantar pesos", "Monitorar cogumelo", "Jogar videogame", "Registrar temperatura",
            "Lançar frisbee",
        ),
        (
            "Cozinhar peixe", "Extrair combustível", "Ajudar critter", "Içar suprimentos",
            "Minerar minérios", "Polir gema", "Preparar vegetais", "Trocar jarro de água",
            "Regar plantas",
        ),
    ),
}


APP_LANGUAGES = ("en", "pt", "es")
DEFAULT_LANGUAGE = "en"
LANGUAGE_SETTING = "language"
LANGUAGE_NAMES = {"en": "English", "pt": "Português", "es": "Español"}

_UI_STRINGS = (
    ('brand_symbol', 'HoryNotes symbol', 'Símbolo HoryNotes', 'Símbolo de HoryNotes'),
    ('heading_tooltip', 'Triple-click toggles Alt+Tab • Ctrl+Alt+Shift+H', '3 cliques alternam o Alt+Tab • Ctrl+Alt+Shift+H', '3 clics alternan el Alt+Tab • Ctrl+Alt+Shift+H'),
    ('minimize_tip', 'Collapse to the bubble', 'Encolher para a bolinha', 'Contraer a la burbuja'),
    ('minimize_a11y', 'Collapse note', 'Encolher nota', 'Contraer nota'),
    ('done_text', 'Done', 'Concluído', 'Listo'),
    ('done_tip', 'Archive note and start a new one', 'Arquivar nota e iniciar outra', 'Archivar nota e iniciar otra'),
    ('done_a11y', "Archive this match's note", 'Arquivar a nota desta partida', 'Archivar la nota de esta partida'),
    ('menu_tip', 'History, tasks and language', 'Histórico, tarefas e idioma', 'Historial, tareas e idioma'),
    ('menu_a11y', 'Open menu', 'Abrir menu', 'Abrir menú'),
    ('menu_history', 'Match history', 'Histórico de partidas', 'Historial de partidas'),
    ('menu_tasks', 'Tasks', 'Tarefas', 'Tareas'),
    ('menu_open_hn', 'Open .hn...', 'Abrir .hn...', 'Abrir .hn...'),
    ('menu_language', 'Language', 'Idioma', 'Idioma'),
    ('back_tip', 'Back to notes', 'Voltar para as notas', 'Volver a las notas'),
    ('back_a11y', 'Back to notes', 'Voltar para as notas', 'Volver a las notas'),
    ('close_tip', 'Quit', 'Sair', 'Salir'),
    ('close_a11y', 'Quit HoryNotes', 'Sair do HoryNotes', 'Salir de HoryNotes'),
    ('editor_placeholder', 'e.g. impostor in Electrical at 21:14', 'Ex.: impostor na elétrica às 21:14', 'Ej.: impostor en Electricidad a las 21:14'),
    ('bubble_open_tip', 'Open quick note', 'Abrir nota rápida', 'Abrir nota rápida'),
    ('bubble_active_tip', 'Match in progress — open note', 'Partida em andamento — abrir nota', 'Partida en curso — abrir nota'),
    ('bubble_a11y', 'Open HoryNotes', 'Abrir HoryNotes', 'Abrir HoryNotes'),
    ('bubble_a11y_active', 'Open HoryNotes — match in progress', 'Abrir HoryNotes — partida em andamento', 'Abrir HoryNotes — partida en curso'),
    ('resize_tip', 'Resize note (arrow keys when focused)', 'Redimensionar nota (setas quando em foco)', 'Redimensionar nota (flechas cuando está enfocada)'),
    ('resize_a11y', 'Resize note', 'Redimensionar nota', 'Redimensionar nota'),
    ('feedback_nothing', 'Nothing to archive', 'Nada para arquivar', 'Nada que archivar'),
    ('feedback_saved', 'Saved', 'Salvo', 'Guardado'),
    ('feedback_archived', 'Note archived', 'Nota arquivada', 'Nota archivada'),
    ('tasks_title', 'Tasks', 'Tarefas', 'Tareas'),
    ('tasks_subtitle_map', 'Quick guide • {map}', 'Guia rápido • {map}', 'Guía rápida • {map}'),
    ('tasks_map_tip', 'Choose map', 'Escolher mapa', 'Elegir mapa'),
    ('tasks_map_a11y', 'Choose Among Us map', 'Escolher mapa de Among Us', 'Elegir mapa de Among Us'),
    ('tasks_category', 'Category', 'Categoria', 'Categoría'),
    ('tasks_room', 'By room', 'Por sala', 'Por sala'),
    ('tasks_room_tip', 'View tasks by room', 'Ver tarefas por sala', 'Ver tareas por sala'),
    ('tasks_room_disabled_tip', 'By room is available on The Skeld', 'Por sala disponível no The Skeld', 'Por sala disponible en The Skeld'),
    ('history_title', 'Match history', 'Histórico de partidas', 'Historial de partidas'),
    ('history_count_one', '{count} match stored', '{count} partida armazenada', '{count} partida guardada'),
    ('history_count_many', '{count} matches stored', '{count} partidas armazenadas', '{count} partidas guardadas'),
    ('history_empty_subtitle', 'No matches recorded yet', 'Nenhuma partida registrada ainda', 'Aún no hay partidas registradas'),
    ('history_empty_body', 'When a match ends, click Done to archive the current note.', 'Ao terminar uma partida, clique em Concluído para arquivar a nota atual.', 'Al terminar una partida, haz clic en Listo para archivar la nota actual.'),
    ('history_export_all', 'Export all', 'Exportar tudo', 'Exportar todo'),
    ('history_export_all_tip', 'Export every match to one .zip file (.txt and .hn)', 'Exportar todas as partidas em um arquivo .zip (.txt e .hn)', 'Exportar todas las partidas en un archivo .zip (.txt y .hn)'),
    ('history_export_all_a11y', 'Export all matches to a ZIP file', 'Exportar todas as partidas em arquivo ZIP', 'Exportar todas las partidas en un archivo ZIP'),
    ('history_load_more', 'Load more', 'Carregar mais', 'Cargar más'),
    ('history_load_more_remaining', 'Load more ({remaining} left)', 'Carregar mais ({remaining} restantes)', 'Cargar más ({remaining} restantes)'),
    ('history_load_more_tip', 'Show more matches from history', 'Mostrar mais partidas do histórico', 'Mostrar más partidas del historial'),
    ('history_load_more_a11y', 'Load more matches', 'Carregar mais partidas', 'Cargar más partidas'),
    ('history_export_txt', 'Export .txt', 'Exportar .txt', 'Exportar .txt'),
    ('history_export_txt_tip', 'Export this note as a text file', 'Exportar esta nota como arquivo de texto', 'Exportar esta nota como archivo de texto'),
    ('history_view_hn', 'View .hn', 'Ver .hn', 'Ver .hn'),
    ('history_view_hn_tip', "View this match's .hn log", 'Visualizar o registro .hn desta partida', 'Ver el registro .hn de esta partida'),
    ('history_view_hn_a11y', "View this match's .hn log", 'Visualizar registro .hn desta partida', 'Ver registro .hn de esta partida'),
    ('history_export_hn', 'Export .hn', 'Exportar .hn', 'Exportar .hn'),
    ('history_export_hn_tip', "Export this match's typing log", 'Exportar o registro de digitação desta partida', 'Exportar el registro de escritura de esta partida'),
    ('history_export_hn_a11y', "Export this match's .hn log", 'Exportar o registro .hn desta partida', 'Exportar el registro .hn de esta partida'),
    ('history_remove', 'Remove', 'Remover', 'Eliminar'),
    ('history_remove_tip', 'Remove this match from history', 'Remover esta partida do histórico', 'Eliminar esta partida del historial'),
    ('history_remove_title', 'Remove match?', 'Remover partida?', '¿Eliminar partida?'),
    ('history_remove_body', "This note will be removed from local history and can't be recovered.", 'Esta nota será removida do histórico local e não poderá ser recuperada.', 'Esta nota se eliminará del historial local y no se podrá recuperar.'),
    ('history_cancel', 'Cancel', 'Cancelar', 'Cancelar'),
    ('history_export_dialog_title', 'Export match note', 'Exportar nota da partida', 'Exportar nota de la partida'),
    ('history_export_filter', 'Text file (*.txt)', 'Arquivo de texto (*.txt)', 'Archivo de texto (*.txt)'),
    ('history_export_hn_dialog_title', 'Export .hn log', 'Exportar registro .hn', 'Exportar registro .hn'),
    ('history_export_hn_filter', 'HoryNotes log (*.hn)', 'Registro HoryNotes (*.hn)', 'Registro de HoryNotes (*.hn)'),
    ('history_export_all_dialog_title', 'Export all matches', 'Exportar todas as partidas', 'Exportar todas las partidas'),
    ('history_export_all_zip_name', 'horynotes-matches.zip', 'horynotes-partidas.zip', 'horynotes-partidas.zip'),
    ('history_export_zip_filter', 'ZIP file (*.zip)', 'Arquivo ZIP (*.zip)', 'Archivo ZIP (*.zip)'),
    ('export_basename', 'horynotes-match', 'horynotes-partida', 'horynotes-partida'),
    ('export_text_header', 'HoryNotes — match', 'HoryNotes — partida', 'HoryNotes — partida'),
    ('export_text_date', 'Date', 'Data', 'Fecha'),
    ('error_export_title', "Couldn't export the file", 'Não foi possível exportar', 'No se pudo exportar'),
    ('error_export_body', 'Check the folder permissions and try again.', 'Verifique as permissões da pasta e tente novamente.', 'Revisa los permisos de la carpeta e inténtalo de nuevo.'),
    ('error_open_title', "Couldn't open the file", 'Não foi possível abrir', 'No se pudo abrir'),
    ('error_open_body', 'Check that the file exists and is readable, then try again.', 'Verifique se o arquivo existe e pode ser lido e tente novamente.', 'Comprueba que el archivo exista y se pueda leer e inténtalo de nuevo.'),
    ('open_hn_dialog_title', 'Open .hn log', 'Abrir registro .hn', 'Abrir registro .hn'),
    ('open_hn_filter', 'HoryNotes log (*.hn);;All files (*)', 'Registro HoryNotes (*.hn);;Todos os arquivos (*)', 'Registro de HoryNotes (*.hn);;Todos los archivos (*)'),
    ('hn_title', '.hn log', 'Registro .hn', 'Registro .hn'),
    ('hn_legacy', 'Legacy format', 'Formato antigo', 'Formato antiguo'),
    ('hn_duration', 'Duration {time}', 'Duração {time}', 'Duración {time}'),
    ('hn_play', 'Play', 'Reproduzir', 'Reproducir'),
    ('hn_play_a11y', 'Play .hn log', 'Reproduzir registro .hn', 'Reproducir registro .hn'),
    ('hn_pause_a11y', 'Pause .hn log', 'Pausar registro .hn', 'Pausar registro .hn'),
    ('hn_pause', 'Pause', 'Pausar', 'Pausar'),
    ('hn_speed', 'Playback speed', 'Velocidade da reprodução', 'Velocidad de reproducción'),
    ('hn_progress_tip', 'Log position', 'Posição do registro', 'Posición del registro'),
    ('hn_progress_a11y', 'Position in the .hn log', 'Posição do registro .hn', 'Posición del registro .hn'),
)

UI_STRINGS = {
    key: {"en": en, "pt": pt, "es": es} for key, en, pt, es in _UI_STRINGS
}

TASK_TEXT_EN = {
    'Longas': 'Long',
    'Comuns': 'Common',
    'Curtas': 'Short',
    '6 tarefas em várias etapas': '6 multi-step tasks',
    'Todos recebem quando esta categoria está ativa': 'Everyone gets these when this category is active',
    '10 tarefas de conclusão rápida': '10 quick tasks',
    'Administração': 'Admin',
    'Armas': 'Weapons',
    'Cafeteria': 'Cafeteria',
    'Depósito': 'Storage',
    'Elétrica': 'Electrical',
    'Escudos': 'Shields',
    'MedBay': 'MedBay',
    'Motores': 'Engines',
    'Navegação': 'Navigation',
    'O2': 'O2',
    'Reator': 'Reactor',
    'Comum': 'Common',
    'Curta': 'Short',
    'Longa': 'Long',
    'Curta • visual': 'Short • visual',
    'Longa • visual': 'Long • visual',
    'Abastecer motores': 'Fuel Engines',
    'Abrir canais de água': 'Open Waterways',
    'Ajudar critter': 'Help Critter',
    'Alinhar saída do motor': 'Align Engine Output',
    'Alinhar telescópio': 'Align Telescope',
    'Assar marshmallow': 'Roast Marshmallow',
    'Ativar escudos': 'Prime Shields',
    'Calibrar distribuidor': 'Calibrate Distributor',
    'Coletar amostras': 'Collect Samples',
    'Coletar conchas': 'Collect Seashells',
    'Comprar bebida': 'Buy Beverage',
    'Consertar antena': 'Fix Antenna',
    'Consertar chuveiro': 'Fix Shower',
    'Consertar fiação': 'Fix Wiring',
    'Consertar nó climático (CA, MLG)': 'Fix Weather Node (CA, MLG)',
    'Consertar nó climático (TB, IRO, PD, GI)': 'Fix Weather Node (TB, IRO, PD, GI)',
    'Construir castelo de areia': 'Build Sandcastle',
    'Cozinhar peixe': 'Cook Fish',
    'Desbloquear cofre': 'Unlock Safe',
    'Desbloquear manifolds': 'Unlock Manifolds',
    'Descontaminar': 'Decontaminate',
    'Destruir asteroides': 'Clear Asteroids',
    'Desviar energia': 'Divert Power',
    'Desviar energia (Laboratório)': 'Divert Power (Laboratory)',
    'Desviar energia (fora do Laboratório)': 'Divert Power (outside Laboratory)',
    'Encher recipientes': 'Fill Canisters',
    'Encontrar sinal': 'Find Signal',
    'Enviar dados': 'Upload Data',
    'Enviar escaneamento': 'Submit Scan',
    'Escanear cartão de embarque': 'Scan Boarding Pass',
    'Estabilizar direção': 'Stabilize Steering',
    'Esvaziar lixo': 'Empty Garbage',
    'Executar diagnóstico': 'Run Diagnostics',
    'Extrair combustível': 'Extract Fuel',
    'Girar gerador': 'Crank Generator',
    'Guardar artefatos': 'Store Artifacts',
    'Guardar pistolas': 'Store Pistols',
    'Guardar rifles': 'Store Rifles',
    'Iniciar reator': 'Start Reactor',
    'Iniciar ventiladores': 'Start Fans',
    'Inserir chaves': 'Insert Keys',
    'Inserir código de identificação': 'Insert ID Code',
    'Inspecionar amostra': 'Inspect Sample',
    'Içar suprimentos': 'Hoist Supplies',
    'Jogar videogame': 'Play Video Game',
    'Lançar frisbee': 'Throw Frisbee',
    'Levantar pesos': 'Lift Weights',
    'Limpar banheiro': 'Clean Toilet',
    'Limpar filtro de O2': 'Clean O2 Filter',
    'Limpar ventilação': 'Clean Vent',
    'Medir clima': 'Measure Weather',
    'Minerar minérios': 'Mine Ores',
    'Monitorar cogumelo': 'Monitor Mushroom',
    'Monitorar árvore': 'Monitor Tree',
    'Montar artefato': 'Assemble Artifact',
    'Montar hambúrguer': 'Assemble Burger',
    'Organizar amostras': 'Sort Samples',
    'Organizar registros': 'Sort Records',
    'Passar o cartão': 'Swipe Card',
    'Pegar toalhas': 'Pick Up Towels',
    'Polir gema': 'Polish Gem',
    'Polir rubi': 'Polish Ruby',
    'Preparar vegetais': 'Prepare Vegetables',
    'Processar dados': 'Process Data',
    'Rebobinar fitas': 'Rewind Tapes',
    'Regar plantas': 'Water Plants',
    'Registrar temperatura': 'Record Temperature',
    'Reiniciar Wi‑Fi': 'Reset Wi-Fi',
    'Reiniciar disjuntores': 'Reset Breakers',
    'Reparar broca': 'Repair Drill',
    'Revelar fotos': 'Develop Photos',
    'Traçar rota': 'Chart Course',
    'Trocar jarro de água': 'Replace Water Jug',
    'Trocar peças': 'Replace Parts',
    'Vestir manequim': 'Dress Mannequin',
    '3 painéis, na ordem indicada': '3 panels, in the shown order',
    'Armas • tarefa visual': 'Weapons • visual task',
    'Cafeteria ou O2 → Depósito': 'Cafeteria or O2 → Storage',
    'Depósito → motor superior/inferior': 'Storage → upper/lower engine',
    'Elétrica → um dos sistemas': 'Electrical → one of the systems',
    'Escudos • tarefa visual': 'Shields • visual task',
    'MedBay • tarefa visual': 'MedBay • visual task',
    'MedBay; aguarde a análise': 'MedBay; wait for the analysis',
    'Motor superior → motor inferior': 'Upper Engine → Lower Engine',
    'um sistema → Administração': 'one system → Admin',
}

TASK_TEXT_ES = {
    'Longas': 'Largas',
    'Comuns': 'Comunes',
    'Curtas': 'Cortas',
    '6 tarefas em várias etapas': '6 tareas de varios pasos',
    'Todos recebem quando esta categoria está ativa': 'Todos las reciben cuando esta categoría está activa',
    '10 tarefas de conclusão rápida': '10 tareas rápidas',
    'Administração': 'Administración',
    'Armas': 'Armas',
    'Cafeteria': 'Cafetería',
    'Depósito': 'Almacén',
    'Elétrica': 'Electricidad',
    'Escudos': 'Escudos',
    'MedBay': 'MedBay',
    'Motores': 'Motores',
    'Navegação': 'Navegación',
    'O2': 'O2',
    'Reator': 'Reactor',
    'Comum': 'Común',
    'Curta': 'Corta',
    'Longa': 'Larga',
    'Curta • visual': 'Corta • visual',
    'Longa • visual': 'Larga • visual',
    'Abastecer motores': 'Llenar motores',
    'Abrir canais de água': 'Abrir conductos de agua',
    'Ajudar critter': 'Ayudar a la criatura',
    'Alinhar saída do motor': 'Alinear salida del motor',
    'Alinhar telescópio': 'Alinear telescopio',
    'Assar marshmallow': 'Asar malvavisco',
    'Ativar escudos': 'Activar escudos',
    'Calibrar distribuidor': 'Calibrar distribuidor',
    'Coletar amostras': 'Recoger muestras',
    'Coletar conchas': 'Recoger conchas',
    'Comprar bebida': 'Comprar bebida',
    'Consertar antena': 'Arreglar antena',
    'Consertar chuveiro': 'Arreglar ducha',
    'Consertar fiação': 'Arreglar cableado',
    'Consertar nó climático (CA, MLG)': 'Arreglar nodo climático (CA, MLG)',
    'Consertar nó climático (TB, IRO, PD, GI)': 'Arreglar nodo climático (TB, IRO, PD, GI)',
    'Construir castelo de areia': 'Construir castillo de arena',
    'Cozinhar peixe': 'Cocinar pescado',
    'Desbloquear cofre': 'Abrir caja fuerte',
    'Desbloquear manifolds': 'Desbloquear colectores',
    'Descontaminar': 'Descontaminar',
    'Destruir asteroides': 'Destruir asteroides',
    'Desviar energia': 'Desviar energía',
    'Desviar energia (Laboratório)': 'Desviar energía (Laboratorio)',
    'Desviar energia (fora do Laboratório)': 'Desviar energía (fuera del laboratorio)',
    'Encher recipientes': 'Llenar contenedores',
    'Encontrar sinal': 'Encontrar señal',
    'Enviar dados': 'Subir datos',
    'Enviar escaneamento': 'Enviar escaneo',
    'Escanear cartão de embarque': 'Escanear tarjeta de embarque',
    'Estabilizar direção': 'Estabilizar dirección',
    'Esvaziar lixo': 'Vaciar basura',
    'Executar diagnóstico': 'Ejecutar diagnóstico',
    'Extrair combustível': 'Extraer combustible',
    'Girar gerador': 'Girar generador',
    'Guardar artefatos': 'Guardar artefactos',
    'Guardar pistolas': 'Guardar pistolas',
    'Guardar rifles': 'Guardar rifles',
    'Iniciar reator': 'Iniciar reactor',
    'Iniciar ventiladores': 'Encender ventiladores',
    'Inserir chaves': 'Insertar llaves',
    'Inserir código de identificação': 'Insertar código de identificación',
    'Inspecionar amostra': 'Inspeccionar muestra',
    'Içar suprimentos': 'Izar suministros',
    'Jogar videogame': 'Jugar videojuego',
    'Lançar frisbee': 'Lanzar frisbee',
    'Levantar pesos': 'Levantar pesas',
    'Limpar banheiro': 'Limpiar baño',
    'Limpar filtro de O2': 'Limpiar filtro de O2',
    'Limpar ventilação': 'Limpiar ventilación',
    'Medir clima': 'Medir clima',
    'Minerar minérios': 'Minar minerales',
    'Monitorar cogumelo': 'Monitorear hongo',
    'Monitorar árvore': 'Monitorear árbol',
    'Montar artefato': 'Ensamblar artefacto',
    'Montar hambúrguer': 'Armar hamburguesa',
    'Organizar amostras': 'Organizar muestras',
    'Organizar registros': 'Organizar registros',
    'Passar o cartão': 'Pasar la tarjeta',
    'Pegar toalhas': 'Recoger toallas',
    'Polir gema': 'Pulir gema',
    'Polir rubi': 'Pulir rubí',
    'Preparar vegetais': 'Preparar verduras',
    'Processar dados': 'Procesar datos',
    'Rebobinar fitas': 'Rebobinar cintas',
    'Regar plantas': 'Regar plantas',
    'Registrar temperatura': 'Registrar temperatura',
    'Reiniciar Wi‑Fi': 'Reiniciar Wi-Fi',
    'Reiniciar disjuntores': 'Reiniciar interruptores',
    'Reparar broca': 'Reparar taladro',
    'Revelar fotos': 'Revelar fotos',
    'Traçar rota': 'Trazar rumbo',
    'Trocar jarro de água': 'Cambiar garrafón de agua',
    'Trocar peças': 'Reemplazar piezas',
    'Vestir manequim': 'Vestir maniquí',
    '3 painéis, na ordem indicada': '3 paneles, en el orden indicado',
    'Armas • tarefa visual': 'Armas • tarea visual',
    'Cafeteria ou O2 → Depósito': 'Cafetería u O2 → Almacén',
    'Depósito → motor superior/inferior': 'Almacén → motor superior/inferior',
    'Elétrica → um dos sistemas': 'Electricidad → uno de los sistemas',
    'Escudos • tarefa visual': 'Escudos • tarea visual',
    'MedBay • tarefa visual': 'MedBay • tarea visual',
    'MedBay; aguarde a análise': 'MedBay; espera el análisis',
    'Motor superior → motor inferior': 'Motor superior → motor inferior',
    'um sistema → Administração': 'un sistema → Administración',
}

TASK_TEXT = {"en": TASK_TEXT_EN, "es": TASK_TEXT_ES}

_LANGUAGE = "pt"


def _normalize_language(code: Optional[str]) -> str:
    if not code:
        return ""
    base = str(code).replace("_", "-").split("-", 1)[0].lower()
    return base if base in APP_LANGUAGES else ""


def _system_language() -> str:
    return _normalize_language(QLocale.system().name()) or DEFAULT_LANGUAGE


def _load_language(settings: QSettings) -> str:
    saved = settings.value(LANGUAGE_SETTING)
    return (
        _normalize_language(saved if isinstance(saved, str) else "")
        or _system_language()
    )


def _set_language(code: str) -> None:
    global _LANGUAGE
    normalized = _normalize_language(code)
    if normalized:
        _LANGUAGE = normalized


def _t(key: str, **kwargs) -> str:
    entry = UI_STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_LANGUAGE) or entry[DEFAULT_LANGUAGE]
    return text.format(**kwargs) if kwargs else text


def _localize_task_text(text: str) -> str:
    if _LANGUAGE == "pt" or not text:
        return text
    table = TASK_TEXT.get(_LANGUAGE, {})
    if text in table:
        return table[text]
    match = re.fullmatch(r"(\d+) tarefas?( compartilhadas)?", text)
    if match is None:
        return text
    count = int(match.group(1))
    shared = bool(match.group(2))
    plural = "" if count == 1 else "s"
    if _LANGUAGE == "en":
        return f"{count} shared task{plural}" if shared else f"{count} task{plural}"
    return f"{count} tarea{plural} compartida{plural}" if shared else f"{count} tarea{plural}"


def _format_saved_at(moment: datetime) -> str:
    pattern = "%m/%d/%Y • %H:%M" if _LANGUAGE == "en" else "%d/%m/%Y • %H:%M"
    return moment.strftime(pattern)


def _reduced_motion_requested() -> bool:
    """Honor the desktop equivalent of prefers-reduced-motion when available."""
    if os.environ.get("HORYHOURS_REDUCED_MOTION", "").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }:
        return True
    if sys.platform.startswith("linux") and shutil.which("gsettings"):
        try:
            result = subprocess.run(
                ["gsettings", "get", "org.gnome.desktop.interface", "enable-animations"],
                capture_output=True,
                text=True,
                timeout=0.4,
            )
        except (OSError, subprocess.SubprocessError):
            return False
        return result.returncode == 0 and result.stdout.strip() == "false"
    return False


def _ui_font(size: int, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    """Prefer a calm, readable UI face while keeping a sensible Linux fallback."""
    families = QFontDatabase.families()
    for family in ("IBM Plex Sans", "Noto Sans", "Cantarell", "Liberation Sans"):
        if family in families:
            font = QFont(family, size, weight)
            font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
            return font
    return QFont("Sans", size, weight)


def _history_entry_text(entry: dict[str, str]) -> str:
    return (
        f"{_t('export_text_header')}\n"
        f"{_t('export_text_date')}: {entry['savedAt']}\n\n{entry['note']}\n"
    )


def _history_entry_basename(entry: dict[str, str], index: int) -> str:
    safe_date = "".join(
        character if character.isalnum() else "-" for character in entry["savedAt"]
    ).strip("-")
    return f"{_t('export_basename')}-{index + 1:03d}-{safe_date}"


def _history_entry_filename(entry: dict[str, str], index: int) -> str:
    return f"{_history_entry_basename(entry, index)}.txt"


def _history_entry_hn_filename(entry: dict[str, str], index: int) -> str:
    return f"{_history_entry_basename(entry, index)}.hn"


def _platform_newlines(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if os.name == "nt":
        return normalized.replace("\n", "\r\n")
    return normalized


def _write_export_text(filename: str, text: str) -> None:
    with open(filename, "w", encoding="utf-8", newline="") as exported:
        exported.write(_platform_newlines(text))


def _format_elapsed(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def _render_hn_document(
    ops: list[dict],
    initial_text: str,
    started_at: Optional[datetime],
    saved_at: str,
    final_text: str,
) -> str:
    clean_ops: list[dict] = []
    for op in ops:
        if not isinstance(op, dict):
            continue
        insert = op.get("insert", "")
        if not isinstance(insert, str):
            continue
        try:
            timestamp = round(max(0.0, float(op.get("t", 0.0))), 3)
            position = max(0, int(op.get("pos", 0)))
            remove = max(0, int(op.get("remove", 0)))
        except (TypeError, ValueError):
            continue
        clean_ops.append(
            {"t": timestamp, "pos": position, "remove": remove, "insert": insert}
        )
    if not clean_ops:
        initial_text = final_text
    duration = clean_ops[-1]["t"] if clean_ops else 0.0
    document = {
        "format": HN_DOCUMENT_FORMAT,
        "version": HN_DOCUMENT_VERSION,
        "startedAt": started_at.isoformat() if started_at is not None else "",
        "savedAt": saved_at,
        "duration": duration,
        "initialText": initial_text,
        "finalText": final_text,
        "ops": clean_ops,
    }
    return json.dumps(document, ensure_ascii=False, indent=2) + "\n"


def _parse_hn_document(content: str) -> Optional[dict]:
    try:
        document = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(document, dict) or document.get("format") != HN_DOCUMENT_FORMAT:
        return None
    raw_ops = document.get("ops")
    if isinstance(raw_ops, list):
        ops: list[dict] = []
        for raw in raw_ops:
            if not isinstance(raw, dict):
                continue
            insert = raw.get("insert", "")
            if not isinstance(insert, str):
                continue
            try:
                timestamp = max(0.0, float(raw.get("t", 0.0)))
                position = max(0, int(raw.get("pos", 0)))
                remove = max(0, int(raw.get("remove", 0)))
            except (TypeError, ValueError):
                continue
            ops.append({"t": timestamp, "pos": position, "remove": remove, "insert": insert})
        ops.sort(key=lambda op: op["t"])
        try:
            duration = max(0.0, float(document.get("duration", ops[-1]["t"] if ops else 0.0)))
        except (TypeError, ValueError):
            duration = ops[-1]["t"] if ops else 0.0
        return {
            "mode": "ops",
            "ops": ops,
            "initialText": str(document.get("initialText", "")),
            "duration": max(duration, ops[-1]["t"] if ops else 0.0),
            "savedAt": str(document.get("savedAt", "")),
            "finalText": str(document.get("finalText", "")),
        }
    raw_frames = document.get("frames")
    if not isinstance(raw_frames, list):
        return None
    frames: list[dict] = []
    for raw in raw_frames:
        if not isinstance(raw, dict):
            continue
        text = raw.get("text")
        if not isinstance(text, str):
            continue
        try:
            timestamp = max(0.0, float(raw.get("t", 0.0)))
        except (TypeError, ValueError):
            continue
        frames.append({"t": timestamp, "text": text})
    if not frames:
        return None
    frames.sort(key=lambda frame: frame["t"])
    try:
        duration = max(0.0, float(document.get("duration", frames[-1]["t"])))
    except (TypeError, ValueError):
        duration = frames[-1]["t"]
    return {
        "mode": "frames",
        "frames": frames,
        "initialText": "",
        "ops": [],
        "duration": max(duration, frames[-1]["t"]),
        "savedAt": str(document.get("savedAt", "")),
        "finalText": str(document.get("finalText", frames[-1]["text"])),
    }


class GlobalShortcutListener(QObject):
    """Listen for HoryHours shortcuts globally on X11/XWayland."""

    triggered = pyqtSignal()
    taskSwitcherTriggered = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self._stop = Event()
        self._thread: Optional[Thread] = None
        self._display = None
        self._root = None
        self.available = False

    def start(self) -> bool:
        if not QApplication.platformName().lower().startswith("xcb"):
            return False
        try:
            from Xlib import X, XK, display, error

            connection = display.Display()
            root = connection.screen().root
            space_keycode = connection.keysym_to_keycode(XK.string_to_keysym("space"))
            task_switcher_keycode = connection.keysym_to_keycode(XK.string_to_keysym("h"))
            keycodes = {
                space_keycode: self.triggered,
                task_switcher_keycode: self.taskSwitcherTriggered,
            }
            modifiers_by_keycode = {
                space_keycode: X.ControlMask | X.ShiftMask,
                task_switcher_keycode: X.ControlMask | X.ShiftMask | X.Mod1Mask,
            }
            error_handler = error.CatchError()
            connection.set_error_handler(error_handler)
            for lock_mask in (0, X.LockMask, X.Mod2Mask, X.LockMask | X.Mod2Mask):
                for keycode, modifiers in modifiers_by_keycode.items():
                    root.grab_key(keycode, modifiers | lock_mask, True, X.GrabModeAsync, X.GrabModeAsync)
            connection.sync()
            if error_handler.get_error() is not None:
                connection.close()
                return False
        except Exception:
            try:
                connection.close()
            except (UnboundLocalError, Exception):
                pass
            return False

        self._display = connection
        self._root = root
        self._x_event = X
        self._key_actions = {
            keycode: signal for keycode, signal in keycodes.items()
        }
        self._stop.clear()
        self._thread = Thread(target=self._run, name="horyhours-global-shortcut", daemon=True)
        self._thread.start()
        self.available = True
        return True

    def _run(self) -> None:
        import select

        while not self._stop.is_set() and self._display is not None:
            ready, _, _ = select.select([self._display.fileno()], [], [], 0.25)
            if not ready:
                continue
            while self._display.pending_events():
                event = self._display.next_event()
                if event.type == self._x_event.KeyPress:
                    action = self._key_actions.get(event.detail)
                    if action is not None:
                        action.emit()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=0.4)
        if self._root is not None:
            try:
                self._root.ungrab_key(0, 0)
                self._display.sync()
                self._display.close()
            except Exception:
                pass
        self._display = None
        self._root = None
        self.available = False


class HyprlandOverlay(QObject):
    """Keep the note pinned above fullscreen games on Hyprland."""

    overlayRequested = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self.available = False
        self._signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE", "")
        self._hyprctl = shutil.which("hyprctl")
        self._pid = os.getpid()
        self._address: Optional[str] = None
        self._pinned_address: Optional[str] = None
        self._stop = Event()
        self._thread: Optional[Thread] = None

    def _socket_path(self) -> Optional[str]:
        runtime_dir = os.environ.get("XDG_RUNTIME_DIR", "")
        candidates: list[str] = []
        if runtime_dir:
            candidates.append(
                os.path.join(runtime_dir, "hypr", self._signature, ".socket2.sock")
            )
        candidates.append(os.path.join("/tmp/hypr", self._signature, ".socket2.sock"))
        for candidate in candidates:
            if os.path.exists(candidate):
                return candidate
        return None

    def start(self) -> bool:
        if not self._signature or not self._hyprctl:
            return False
        self.available = True
        path = self._socket_path()
        if path is not None:
            self._stop.clear()
            self._thread = Thread(
                target=self._run, args=(path,), name="horynotes-hyprland", daemon=True
            )
            self._thread.start()
        return True

    def _run(self, path: str) -> None:
        while not self._stop.is_set():
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
                    connection.settimeout(0.5)
                    connection.connect(path)
                    connection.settimeout(None)
                    buffer = b""
                    while not self._stop.is_set():
                        chunk = connection.recv(4096)
                        if not chunk:
                            break
                        buffer += chunk
                        while b"\n" in buffer:
                            line, buffer = buffer.split(b"\n", 1)
                            event = line.decode("utf-8", "replace")
                            if event.startswith(
                                ("fullscreen>>", "fullscreenstate>>", "workspace>>")
                            ):
                                self.overlayRequested.emit()
            except OSError:
                if self._stop.wait(0.5):
                    break

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=0.6)
        self._thread = None
        self.available = False

    def _hyprctl_output(self, *args: str) -> str:
        if not self._hyprctl:
            return ""
        try:
            completed = subprocess.run(
                [self._hyprctl, *args],
                capture_output=True,
                text=True,
                timeout=1.5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return ""
        return completed.stdout

    def _find_client(self) -> tuple[Optional[str], dict]:
        output = self._hyprctl_output("-j", "clients")
        try:
            clients = json.loads(output)
        except (json.JSONDecodeError, TypeError):
            return None, {}
        if not isinstance(clients, list):
            return None, {}
        by_pid = [
            client
            for client in clients
            if isinstance(client, dict) and client.get("pid") == self._pid
        ]
        app_name = APP_NAME.lower()
        by_app = [
            client
            for client in clients
            if isinstance(client, dict)
            and (
                app_name in str(client.get("title", "")).lower()
                or app_name in str(client.get("class", "")).lower()
                or app_name in str(client.get("initialClass", "")).lower()
            )
        ]
        for candidates in (by_pid, by_app):
            for client in candidates:
                if str(client.get("title", "")) == APP_NAME:
                    return str(client.get("address", "")), client
            if candidates:
                return str(candidates[0].get("address", "")), candidates[0]
        return None, {}

    def ensure_on_top(self) -> Optional[str]:
        if not self.available:
            return None
        for _ in range(2):
            if self._address is None:
                address, client = self._find_client()
                if not address:
                    return None
                self._address = address
                if client.get("floating") is False:
                    self._hyprctl_output("dispatch", "setfloating", f"address:{address}")
                pinned = client.get("pinned")
                if pinned is True:
                    self._pinned_address = address
                elif pinned is False or self._pinned_address != address:
                    self._hyprctl_output("dispatch", "pin", f"address:{address}")
                    self._pinned_address = address
            address = self._address
            output = self._hyprctl_output(
                "dispatch", "alterzorder", f"top,address:{address}"
            )
            if output.strip() == "ok":
                return address
            self._address = None
            self._pinned_address = None
        return None

    def focus(self) -> None:
        if not self.available:
            return
        address = self.ensure_on_top()
        if address:
            self._hyprctl_output("dispatch", "focuswindow", f"address:{address}")


class DragSurface(QWidget):
    """A small surface that can move the frameless parent window."""

    pressed = pyqtSignal(QPoint)
    dragged = pyqtSignal(QPoint)
    released = pyqtSignal()
    tripleClicked = pyqtSignal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self._pressed = False
        self._drag_press_position: Optional[QPoint] = None
        self._system_move_started = False
        self._mouse_grabbed = False
        self._title_click_count = 0
        self._title_click_timer = QTimer(self)
        self._title_click_timer.setSingleShot(True)
        self._title_click_timer.setInterval(520)
        self._title_click_timer.timeout.connect(self._reset_title_clicks)

    def _reset_title_clicks(self) -> None:
        self._title_click_count = 0

    def _clicked_title(self, event) -> bool:
        child = self.childAt(event.position().toPoint())
        return bool(child and child.objectName() == "heading")

    @staticmethod
    def _is_wayland() -> bool:
        return QApplication.platformName().lower().startswith("wayland")

    @staticmethod
    def _is_x11() -> bool:
        return QApplication.platformName().lower().startswith("xcb")

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() == Qt.MouseButton.LeftButton:
            if self.objectName() == "header" and self._clicked_title(event):
                self._title_click_count = self._title_click_count + 1
                self._title_click_timer.start()
                if self._title_click_count == 3:
                    self._reset_title_clicks()
                    self.tripleClicked.emit()
            self._pressed = True
            self._drag_press_position = event.globalPosition().toPoint()
            self._system_move_started = False
            self.pressed.emit(self._drag_press_position)

            if self._is_x11():
                # X11/XWayland allows a normal mouse grab, so the compact
                # bubble keeps receiving movement even after leaving itself.
                self.grabMouse()
                self._mouse_grabbed = True
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 - Qt API
        if self._pressed:
            global_position = event.globalPosition().toPoint()
            if (
                self._is_wayland()
                and self._drag_press_position is not None
                and not self._system_move_started
                and (global_position - self._drag_press_position).manhattanLength()
                >= QApplication.startDragDistance()
            ):
                # Start only after the click has become a drag, otherwise
                # Wayland can consume the release event needed by the click.
                window_handle = self.window().windowHandle()
                self._system_move_started = bool(
                    window_handle and window_handle.startSystemMove()
                )

            # Wayland's compositor owns the pointer after startSystemMove().
            # On X11/offscreen platforms, retain a small manual fallback.
            if not self._system_move_started:
                self.dragged.emit(global_position)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API
        if self._pressed and event.button() == Qt.MouseButton.LeftButton:
            self._pressed = False
            self._drag_press_position = None
            self._system_move_started = False
            if self._mouse_grabbed:
                self.releaseMouse()
                self._mouse_grabbed = False
            self.released.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)


class Bubble(DragSurface):
    """The only visible surface while the note is collapsed."""

    clicked = pyqtSignal()

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setObjectName("bubble")
        self.setFixedSize(BUBBLE_SIZE, BUBBLE_SIZE)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._press_position: Optional[QPoint] = None
        self._did_drag = False
        self._pressed_visual = False
        self._hovered = False
        self._has_active_note = False
        self.retranslate()

    def keyPressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
            Qt.Key.Key_Space,
        ):
            self.clicked.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def focusInEvent(self, event) -> None:  # noqa: N802 - Qt API
        self.update()
        super().focusInEvent(event)

    def focusOutEvent(self, event) -> None:  # noqa: N802 - Qt API
        self.update()
        super().focusOutEvent(event)

    def retranslate(self) -> None:
        active = self._has_active_note
        self.setToolTip(_t("bubble_active_tip") if active else _t("bubble_open_tip"))
        self.setAccessibleName(_t("bubble_a11y_active") if active else _t("bubble_a11y"))

    def set_has_active_note(self, active: bool) -> None:
        if self._has_active_note != active:
            self._has_active_note = active
            self.retranslate()
            self.update()

    def enterEvent(self, event) -> None:  # noqa: N802 - Qt API
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802 - Qt API
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() == Qt.MouseButton.LeftButton:
            self._press_position = event.globalPosition().toPoint()
            self._did_drag = False
            self._pressed_visual = True
            self.update()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 - Qt API
        if self._press_position is not None:
            current = event.globalPosition().toPoint()
            if (current - self._press_position).manhattanLength() > 5:
                self._did_drag = True
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API
        was_dragging = self._did_drag
        if self._system_move_started and self._press_position is not None:
            final_position = event.globalPosition().toPoint()
            was_dragging = was_dragging or (
                (final_position - self._press_position).manhattanLength()
                >= QApplication.startDragDistance()
            )
        super().mouseReleaseEvent(event)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self._press_position = None
        self._did_drag = False
        self._pressed_visual = False
        self.update()
        if not was_dragging and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Pressing the ball gives the exact small tactile scale recommended by
        # the UI guidelines, while hover only changes luminance.
        scale = 0.96 if self._pressed_visual else 1.0
        size = float(self.width())
        painter.translate(size / 2, size / 2)
        painter.scale(scale, scale)
        painter.translate(-size / 2, -size / 2)

        # A restrained halo keeps the ball readable without turning it into a
        # large glowing widget.
        halo = QPainterPath()
        halo.addEllipse(QRectF(3, 3, size - 6, size - 6))
        painter.fillPath(halo, QColor("#3B392F" if self._hovered else "#2B2923"))

        ball = QPainterPath()
        ball.addEllipse(QRectF(4, 4, size - 8, size - 8))
        painter.fillPath(ball, QColor("#1B1913"))
        focused = self.hasFocus()
        if self._has_active_note:
            outline = "#B8D48A"
        elif focused or self._hovered:
            outline = "#C4BBAA"
        else:
            outline = "#7A7466"
        painter.setPen(QPen(QColor(outline), 2.0 if (focused or self._has_active_note) else 1.2))
        painter.drawPath(ball)

        if self._has_active_note:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#B8D48A"))
            painter.drawEllipse(QRectF(size - 13, 7, 6, 6))

        painter.setPen(QColor("#A99A7A"))
        painter.setFont(_ui_font(22, QFont.Weight.DemiBold))
        painter.drawText(
            QRectF(0, size * 0.25, size, size * 0.5),
            Qt.AlignmentFlag.AlignCenter,
            "✦",
        )


class ResizeHandle(QWidget):
    """An unobtrusive bottom-right handle for the expanded note."""

    def __init__(self, note: "FloatingNote", parent: QWidget) -> None:
        super().__init__(parent)
        self._note = note
        self._manual_origin: Optional[QPoint] = None
        self._manual_geometry: Optional[QRect] = None
        self.setFixedSize(18, 18)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.retranslate()

    def retranslate(self) -> None:
        self.setToolTip(_t("resize_tip"))
        self.setAccessibleName(_t("resize_a11y"))

    def keyPressEvent(self, event) -> None:  # noqa: N802 - Qt API
        step = 12
        deltas = {
            Qt.Key.Key_Left: (-step, 0),
            Qt.Key.Key_Right: (step, 0),
            Qt.Key.Key_Up: (0, -step),
            Qt.Key.Key_Down: (0, step),
        }
        delta = deltas.get(event.key())
        if delta is None:
            super().keyPressEvent(event)
            return
        note = self._note
        if note._animating:
            event.ignore()
            return
        note.setMaximumSize(note._screen_area().size())
        target = note._size_limited_to_screen(
            QSize(
                max(note.panel.minimumWidth(), note.width() + delta[0]),
                max(note.panel.minimumHeight(), note.height() + delta[1]),
            )
        )
        note.resize(target)
        event.accept()

    def focusInEvent(self, event) -> None:  # noqa: N802 - Qt API
        self.update()
        super().focusInEvent(event)

    def focusOutEvent(self, event) -> None:  # noqa: N802 - Qt API
        self.update()
        super().focusOutEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt API
        del event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        focused = self.hasFocus()
        color = QColor("#C4BBAA" if focused else "#7A7466")
        painter.setPen(QPen(color, 1.4))
        width, height = self.width(), self.height()
        for offset in (4, 8, 12):
            painter.drawLine(width - offset, height - 3, width - 3, height - offset)
        if focused:
            painter.setPen(QPen(QColor("#C4BBAA"), 1))
            painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 4, 4)

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() != Qt.MouseButton.LeftButton or self._note._animating:
            event.ignore()
            return
        self._note.setMaximumSize(self._note._screen_area().size())

        window_handle = self._note.windowHandle()
        native_resize = bool(
            window_handle
            and window_handle.startSystemResize(
                Qt.Edge.RightEdge | Qt.Edge.BottomEdge
            )
        )
        if not native_resize:
            self._manual_origin = event.globalPosition().toPoint()
            self._manual_geometry = self._note.geometry()
        event.accept()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802 - Qt API
        if self._manual_origin is None or self._manual_geometry is None:
            super().mouseMoveEvent(event)
            return

        delta = event.globalPosition().toPoint() - self._manual_origin
        self._note.resize(
            max(
                self._note.panel.minimumWidth(),
                self._manual_geometry.width() + delta.x(),
            ),
            max(
                self._note.panel.minimumHeight(),
                self._manual_geometry.height() + delta.y(),
            ),
        )
        event.accept()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.button() == Qt.MouseButton.LeftButton:
            self._manual_origin = None
            self._manual_geometry = None
            event.accept()
            return
        super().mouseReleaseEvent(event)


class SkeldTasksPanel(QWidget):
    """A light, scrollable reference for Among Us tasks."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("tasks-view")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 4, 6, 4)
        outer.setSpacing(8)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.tasks_title = QLabel(self)
        self.tasks_title.setObjectName("tasks-title")
        self.tasks_title.setFont(_ui_font(15, QFont.Weight.DemiBold))
        self.tasks_subtitle = QLabel(self)
        self.tasks_subtitle.setObjectName("tasks-subtitle")
        title_box.addWidget(self.tasks_title)
        title_box.addWidget(self.tasks_subtitle)
        header.addLayout(title_box)
        header.addStretch(1)
        outer.addLayout(header)

        controls = QHBoxLayout()
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(8)

        self.map_selector = QComboBox(self)
        self.map_selector.setObjectName("map-selector")
        self.map_selector.addItems(TASKS_BY_MAP.keys())
        self.map_selector.setCurrentText("The Skeld")
        self.map_selector.currentTextChanged.connect(self._set_map)
        controls.addWidget(self.map_selector, 1)

        view_switcher = QFrame(self)
        view_switcher.setObjectName("task-view-switcher")
        switcher_layout = QHBoxLayout(view_switcher)
        switcher_layout.setContentsMargins(3, 3, 3, 3)
        switcher_layout.setSpacing(3)
        self.category_view = QToolButton(view_switcher)
        self.category_view.setObjectName("task-view-button")
        self.category_view.setCheckable(True)
        self.category_view.setChecked(True)
        self.category_view.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.category_view.clicked.connect(lambda: self._set_view("category"))
        self.room_view = QToolButton(view_switcher)
        self.room_view.setObjectName("task-view-button")
        self.room_view.setCheckable(True)
        self.room_view.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.room_view.clicked.connect(lambda: self._set_view("room"))
        switcher_layout.addWidget(self.category_view)
        switcher_layout.addWidget(self.room_view)
        controls.addWidget(view_switcher, 1)
        outer.addLayout(controls)

        scroll = QScrollArea(self)
        scroll.setObjectName("tasks-scroll")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget(scroll)
        content.setObjectName("tasks-content")
        self.sections = QVBoxLayout(content)
        self.sections.setContentsMargins(0, 0, 0, 0)
        self.sections.setSpacing(6)
        self._view_mode = "category"
        self._map_name = "The Skeld"
        self._render_sections()
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)
        self.retranslate()

    def retranslate(self) -> None:
        self.tasks_title.setText(_t("tasks_title"))
        self.map_selector.setToolTip(_t("tasks_map_tip"))
        self.map_selector.setAccessibleName(_t("tasks_map_a11y"))
        self.category_view.setText(_t("tasks_category"))
        self.room_view.setText(_t("tasks_room"))
        self._update_subtitle()
        self._update_room_view_state()
        self._render_sections()

    def _update_subtitle(self) -> None:
        self.tasks_subtitle.setText(_t("tasks_subtitle_map", map=self._map_name))

    def _update_room_view_state(self) -> None:
        is_skeld = self._map_name == "The Skeld"
        self.room_view.setEnabled(is_skeld)
        self.room_view.setToolTip(
            _t("tasks_room_tip") if is_skeld else _t("tasks_room_disabled_tip")
        )

    def _set_view(self, mode: str) -> None:
        if self._view_mode == mode:
            self.category_view.setChecked(mode == "category")
            self.room_view.setChecked(mode == "room")
            return
        self._view_mode = mode
        self.category_view.setChecked(mode == "category")
        self.room_view.setChecked(mode == "room")
        self._render_sections()

    def _set_map(self, map_name: str) -> None:
        self._map_name = map_name
        self._update_subtitle()
        is_skeld = map_name == "The Skeld"
        self._update_room_view_state()
        if not is_skeld and self._view_mode == "room":
            self._view_mode = "category"
            self.category_view.setChecked(True)
        self._render_sections()

    def _render_sections(self) -> None:
        while self.sections.count():
            item = self.sections.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()

        groups = (
            SKELD_TASKS_BY_ROOM
            if self._map_name == "The Skeld" and self._view_mode == "room"
            else TASKS_BY_MAP[self._map_name]
        )
        for title_text, detail, tasks in groups:
            section = QFrame(self)
            section.setObjectName("task-section")
            section_layout = QVBoxLayout(section)
            section_layout.setContentsMargins(12, 10, 12, 10)
            section_layout.setSpacing(3)
            section_header = QHBoxLayout()
            section_header.setContentsMargins(0, 0, 0, 2)
            section_header.setSpacing(8)
            section_title = QLabel(_localize_task_text(title_text), section)
            section_title.setObjectName("task-section-title")
            section_title.setFont(_ui_font(10, QFont.Weight.DemiBold))
            section_detail = QLabel(_localize_task_text(detail), section)
            section_detail.setObjectName("task-section-detail")
            section_detail.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            section_header.addWidget(section_title)
            section_header.addStretch(1)
            section_header.addWidget(section_detail)
            section_layout.addLayout(section_header)
            for task_name, location in tasks:
                task_text = f"<span>•</span> <b>{_localize_task_text(task_name)}</b>"
                if location:
                    task_text += f" <em>— {_localize_task_text(location)}</em>"
                task = QLabel(task_text, section)
                task.setObjectName("task-row")
                task.setTextFormat(Qt.TextFormat.RichText)
                task.setWordWrap(True)
                section_layout.addWidget(task)
            self.sections.addWidget(section)
        self.sections.addStretch(1)


class MatchHistoryPanel(QWidget):
    """Local archive with export and confirmed removal controls."""

    def __init__(
        self,
        parent: QWidget,
        entries: list[dict[str, str]],
        remove_entry: Callable[[int], None],
        view_entry: Callable[[dict], None],
    ) -> None:
        super().__init__(parent)
        self._entries = list(entries)
        self._remove_entry = remove_entry
        self._view_entry = view_entry
        self.setObjectName("history-view")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(2, 2, 2, 2)
        outer.setSpacing(8)

        header = QHBoxLayout()
        header.setContentsMargins(2, 0, 2, 0)
        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        self.title_label = QLabel(self)
        self.title_label.setObjectName("history-title")
        self.title_label.setFont(_ui_font(14, QFont.Weight.DemiBold))
        self.history_subtitle = QLabel(self)
        self.history_subtitle.setObjectName("history-subtitle")
        title_box.addWidget(self.title_label)
        title_box.addWidget(self.history_subtitle)
        header.addLayout(title_box)
        header.addStretch(1)
        export_all = QToolButton(self)
        export_all.setObjectName("history-export-all-button")
        export_all.clicked.connect(lambda: self._export_all(self._entries))
        self.export_all_button = export_all
        header.addWidget(export_all)
        outer.addLayout(header)

        scroll = QScrollArea(self)
        scroll.setObjectName("history-scroll")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content = QWidget(scroll)
        content.setObjectName("history-content")
        self.records = QVBoxLayout(content)
        self.records.setContentsMargins(0, 0, 0, 0)
        self.records.setSpacing(8)
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)
        self.load_more_button = QToolButton(self)
        self.load_more_button.setObjectName("history-more-button")
        self.load_more_button.clicked.connect(self._load_more)
        self.load_more_button.setVisible(False)
        outer.addWidget(self.load_more_button)
        self._rendered = 0
        self._render_entries()
        self.retranslate()

    def retranslate(self) -> None:
        self.title_label.setText(_t("history_title"))
        self.export_all_button.setText(_t("history_export_all"))
        self.export_all_button.setToolTip(_t("history_export_all_tip"))
        self.export_all_button.setAccessibleName(_t("history_export_all_a11y"))
        self.load_more_button.setToolTip(_t("history_load_more_tip"))
        self.load_more_button.setAccessibleName(_t("history_load_more_a11y"))
        self._render_entries(limit=max(HISTORY_PAGE_SIZE, self._rendered))

    def set_entries(self, entries: list[dict[str, str]]) -> None:
        self._entries = list(entries)
        self._render_entries()

    def _clear_records(self) -> None:
        while self.records.count():
            item = self.records.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()

    def _render_entries(self, limit: Optional[int] = None) -> None:
        self._clear_records()
        if self._entries:
            count = len(self._entries)
            key = "history_count_one" if count == 1 else "history_count_many"
            self.history_subtitle.setText(_t(key, count=count))
            self._rendered = 0
            self._append_cards(limit if limit is not None else HISTORY_PAGE_SIZE)
        else:
            self.history_subtitle.setText(_t("history_empty_subtitle"))
            empty = QLabel(_t("history_empty_body"), self)
            empty.setObjectName("history-empty")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setWordWrap(True)
            self.records.addWidget(empty, 1)
            self.records.addStretch(1)
            self._rendered = 0
            self.load_more_button.setVisible(False)
        self.export_all_button.setEnabled(bool(self._entries))

    def _append_cards(self, count: int) -> None:
        if self.records.count():
            last_item = self.records.itemAt(self.records.count() - 1)
            if last_item is not None and last_item.spacerItem() is not None:
                self.records.takeAt(self.records.count() - 1)
        end = min(self._rendered + count, len(self._entries))
        for index in range(self._rendered, end):
            self.records.addWidget(self._build_entry_card(index, self._entries[index]))
        self._rendered = end
        self.records.addStretch(1)
        remaining = len(self._entries) - self._rendered
        self.load_more_button.setVisible(remaining > 0)
        if remaining > 0:
            self.load_more_button.setText(
                _t("history_load_more_remaining", remaining=remaining)
            )
        else:
            self.load_more_button.setText(_t("history_load_more"))

    def _load_more(self) -> None:
        self._append_cards(HISTORY_PAGE_SIZE)

    def _build_entry_card(self, index: int, entry: dict[str, str]) -> QFrame:
        card = QFrame(self)
        card.setObjectName("history-entry")
        entry_layout = QHBoxLayout(card)
        entry_layout.setContentsMargins(8, 8, 10, 8)
        entry_layout.setSpacing(7)
        rail = QFrame(card)
        rail.setObjectName("history-timeline-rail")
        rail.setFixedWidth(9)
        rail_layout = QVBoxLayout(rail)
        rail_layout.setContentsMargins(0, 1, 0, 1)
        rail_layout.setSpacing(0)
        marker = QLabel("•", rail)
        marker.setObjectName("history-timeline-marker")
        marker.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        rail_layout.addWidget(marker)
        rail_layout.addStretch(1)
        entry_layout.addWidget(rail)
        entry_content = QWidget(card)
        card_layout = QVBoxLayout(entry_content)
        card_layout.setContentsMargins(10, 9, 10, 9)
        card_layout.setSpacing(5)
        timestamp = QLabel(entry["savedAt"], card)
        timestamp.setObjectName("history-entry-date")
        timestamp.setFont(_ui_font(9, QFont.Weight.DemiBold))
        note = QLabel(entry["note"], card)
        note.setObjectName("history-entry-note")
        note.setWordWrap(True)
        note.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        actions = QGridLayout()
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setHorizontalSpacing(5)
        actions.setVerticalSpacing(5)
        action_buttons: list[QToolButton] = []
        if entry.get("hn"):
            view_hn = QToolButton(card)
            view_hn.setObjectName("history-view-hn-button")
            view_hn.setText(_t("history_view_hn"))
            view_hn.setToolTip(_t("history_view_hn_tip"))
            view_hn.setAccessibleName(_t("history_view_hn_a11y"))
            view_hn.clicked.connect(
                lambda checked=False, saved_entry=entry: self._view_entry(saved_entry)
            )
            action_buttons.append(view_hn)
        export = QToolButton(card)
        export.setObjectName("history-export-button")
        export.setText(_t("history_export_txt"))
        export.setToolTip(_t("history_export_txt_tip"))
        export.clicked.connect(
            lambda checked=False, saved_entry=entry, saved_index=index: self._export_entry(
                saved_entry, saved_index
            )
        )
        action_buttons.append(export)
        if entry.get("hn"):
            export_hn = QToolButton(card)
            export_hn.setObjectName("history-export-hn-button")
            export_hn.setText(_t("history_export_hn"))
            export_hn.setToolTip(_t("history_export_hn_tip"))
            export_hn.setAccessibleName(_t("history_export_hn_a11y"))
            export_hn.clicked.connect(
                lambda checked=False, saved_entry=entry, saved_index=index: self._export_hn_entry(
                    saved_entry, saved_index
                )
            )
            action_buttons.append(export_hn)
        remove = QToolButton(card)
        remove.setObjectName("history-remove-button")
        remove.setText(_t("history_remove"))
        remove.setToolTip(_t("history_remove_tip"))
        remove.clicked.connect(lambda checked=False, saved_index=index: self._confirm_remove(saved_index))
        action_buttons.append(remove)
        for position, button in enumerate(action_buttons):
            actions.addWidget(button, position // 2, position % 2)
        actions.setColumnStretch(2, 1)
        card_layout.addWidget(timestamp)
        card_layout.addWidget(note)
        card_layout.addLayout(actions)
        entry_layout.addWidget(entry_content, 1)
        return card

    def _confirm_remove(self, index: int) -> None:
        dialog = QMessageBox(self.window())
        dialog.setIcon(QMessageBox.Icon.Question)
        dialog.setWindowTitle(_t("history_remove_title"))
        dialog.setText(_t("history_remove_body"))
        remove_button = dialog.addButton(
            _t("history_remove"), QMessageBox.ButtonRole.DestructiveRole
        )
        cancel_button = dialog.addButton(
            _t("history_cancel"), QMessageBox.ButtonRole.RejectRole
        )
        dialog.setDefaultButton(cancel_button)
        dialog.exec()
        if dialog.clickedButton() is not remove_button:
            return
        self._remove_entry(index)
        del self._entries[index]
        self._render_entries(limit=max(HISTORY_PAGE_SIZE, self._rendered))

    def _export_entry(self, entry: dict[str, str], index: int) -> None:
        filename, _ = QFileDialog.getSaveFileName(
            self.window(),
            _t("history_export_dialog_title"),
            _history_entry_filename(entry, index),
            _t("history_export_filter"),
        )
        if not filename:
            return
        if not filename.lower().endswith(".txt"):
            filename += ".txt"
        try:
            _write_export_text(filename, _history_entry_text(entry))
        except OSError as error:
            QMessageBox.warning(
                self.window(), _t("error_export_title"), f"{_t('error_export_body')}\n\n{error}"
            )

    def _export_hn_entry(self, entry: dict[str, str], index: int) -> None:
        filename, _ = QFileDialog.getSaveFileName(
            self.window(),
            _t("history_export_hn_dialog_title"),
            _history_entry_hn_filename(entry, index),
            _t("history_export_hn_filter"),
        )
        if not filename:
            return
        if not filename.lower().endswith(".hn"):
            filename += ".hn"
        try:
            _write_export_text(filename, entry["hn"])
        except OSError as error:
            QMessageBox.warning(
                self.window(), _t("error_export_title"), f"{_t('error_export_body')}\n\n{error}"
            )

    def _export_all(self, entries: list[dict[str, str]]) -> None:
        filename, _ = QFileDialog.getSaveFileName(
            self.window(),
            _t("history_export_all_dialog_title"),
            _t("history_export_all_zip_name"),
            _t("history_export_zip_filter"),
        )
        if not filename:
            return
        if not filename.lower().endswith(".zip"):
            filename += ".zip"
        try:
            with zipfile.ZipFile(filename, "w", zipfile.ZIP_DEFLATED) as archive:
                for index, entry in enumerate(entries):
                    archive.writestr(
                        _history_entry_filename(entry, index),
                        _platform_newlines(_history_entry_text(entry)),
                    )
                    if entry.get("hn"):
                        archive.writestr(
                            _history_entry_hn_filename(entry, index),
                            _platform_newlines(entry["hn"]),
                        )
        except OSError as error:
            QMessageBox.warning(
                self.window(), _t("error_export_title"), f"{_t('error_export_body')}\n\n{error}"
            )


class HnViewerPanel(QWidget):
    """Playback viewer for the unified .hn timeline format."""

    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.setObjectName("hn-viewer")
        self._mode = "frames"
        self._frames: list[dict] = []
        self._ops: list[dict] = []
        self._initial_text = ""
        self._op_index = 0
        self._last_playhead = 0.0
        self._duration = 0.0
        self._playhead = 0.0
        self._playing = False
        self._legacy = False
        self._loaded = False
        self._title = ""
        self._saved_at = ""
        self._current_text: Optional[str] = None
        self._updating_progress = False
        self._timer = QTimer(self)
        self._timer.setInterval(40)
        self._timer.timeout.connect(self._tick)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 4, 4, 4)
        outer.setSpacing(8)

        header = QHBoxLayout()
        header.setContentsMargins(2, 0, 2, 0)
        header.setSpacing(8)
        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        self.title_label = QLabel(self)
        self.title_label.setObjectName("hn-title")
        self.title_label.setFont(_ui_font(14, QFont.Weight.DemiBold))
        self.hn_subtitle = QLabel(self)
        self.hn_subtitle.setObjectName("hn-subtitle")
        title_box.addWidget(self.title_label)
        title_box.addWidget(self.hn_subtitle)
        header.addLayout(title_box)
        header.addStretch(1)
        outer.addLayout(header)

        controls = QHBoxLayout()
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(6)
        self.play_button = QToolButton(self)
        self.play_button.setObjectName("hn-play-button")
        self.play_button.clicked.connect(self._toggle_play)
        controls.addWidget(self.play_button)

        self.speed_selector = QComboBox(self)
        self.speed_selector.setObjectName("hn-speed-selector")
        for label, speed in (
            ("0.25×", 0.25),
            ("0.5×", 0.5),
            ("1×", 1.0),
            ("2×", 2.0),
            ("4×", 4.0),
            ("8×", 8.0),
            ("16×", 16.0),
        ):
            self.speed_selector.addItem(label, speed)
        self.speed_selector.setCurrentIndex(2)
        controls.addWidget(self.speed_selector)

        self.progress = QSlider(Qt.Orientation.Horizontal, self)
        self.progress.setObjectName("hn-progress")
        self.progress.setRange(0, 1000)
        self.progress.setValue(0)
        self.progress.valueChanged.connect(self._seek_from_slider)
        controls.addWidget(self.progress, 1)

        self.time_label = QLabel("00:00:00 / 00:00:00", self)
        self.time_label.setObjectName("hn-time")
        controls.addWidget(self.time_label)
        outer.addLayout(controls)

        self.text = QTextEdit(self)
        self.text.setObjectName("hn-text")
        self.text.setReadOnly(True)
        self.text.setAcceptRichText(False)
        self.text.setFont(_ui_font(12))
        outer.addWidget(self.text, 1)
        time_font = self.time_label.font()
        if hasattr(time_font, "setFeature"):
            time_font.setFeature(QFont.Tag("tnum"), 1)
            self.time_label.setFont(time_font)
        self.retranslate()

    def retranslate(self) -> None:
        self.title_label.setText(_t("hn_title"))
        self.speed_selector.setToolTip(_t("hn_speed"))
        self.speed_selector.setAccessibleName(_t("hn_speed"))
        self.progress.setToolTip(_t("hn_progress_tip"))
        self.progress.setAccessibleName(_t("hn_progress_a11y"))
        self._update_play_button()
        self._update_subtitle()

    def _update_play_button(self) -> None:
        if self._playing:
            self.play_button.setText("⏸")
            self.play_button.setToolTip(_t("hn_pause"))
            self.play_button.setAccessibleName(_t("hn_pause_a11y"))
        else:
            self.play_button.setText("▶")
            self.play_button.setToolTip(_t("hn_play"))
            self.play_button.setAccessibleName(_t("hn_play_a11y"))

    def _update_subtitle(self) -> None:
        if not self._loaded:
            self.hn_subtitle.setText("")
            return
        if self._legacy:
            self.hn_subtitle.setText(self._title or _t("hn_legacy"))
            return
        subtitle = self._title or self._saved_at
        if subtitle:
            self.hn_subtitle.setText(
                f"{subtitle} • {_format_elapsed(self._duration)}"
            )
        else:
            self.hn_subtitle.setText(
                _t("hn_duration", time=_format_elapsed(self._duration))
            )

    def load(self, content: str, title: str = "") -> None:
        self._timer.stop()
        self._playing = False
        self._update_play_button()
        self._loaded = True
        self._title = title
        self._saved_at = ""
        parsed = _parse_hn_document(content)
        if parsed is None:
            self._legacy = True
            self._mode = "frames"
            self._frames = []
            self._ops = []
            self._initial_text = ""
            self._duration = 0.0
            self._playhead = 0.0
            self._last_playhead = 0.0
            self._current_text = content
            self._update_subtitle()
            self.text.setPlainText(content)
            self._set_controls_enabled(False)
            self._update_progress()
            return
        self._legacy = False
        self._mode = parsed["mode"]
        self._frames = parsed.get("frames", [])
        self._ops = parsed.get("ops", [])
        self._initial_text = parsed.get("initialText", "")
        self._saved_at = parsed.get("savedAt", "")
        self._op_index = 0
        self._duration = float(parsed["duration"])
        self._playhead = self._duration
        self._last_playhead = self._duration
        self._current_text = None
        self._update_subtitle()
        playable = self._duration > 0.0
        self.play_button.setEnabled(playable)
        self.speed_selector.setEnabled(playable)
        self.progress.setEnabled(playable)
        self._apply_frame()
        self._update_progress()

    def stop(self) -> None:
        self._timer.stop()
        self._playing = False
        self._update_play_button()

    def _set_controls_enabled(self, enabled: bool) -> None:
        self.play_button.setEnabled(enabled)
        self.speed_selector.setEnabled(enabled)
        self.progress.setEnabled(enabled)

    def _speed(self) -> float:
        value = self.speed_selector.currentData()
        try:
            return float(value)
        except (TypeError, ValueError):
            return 1.0

    def _toggle_play(self) -> None:
        if self._legacy or self._duration <= 0.0:
            return
        if self._playing:
            self._timer.stop()
            self._playing = False
            self._update_play_button()
            return
        if self._playhead >= self._duration:
            self._playhead = 0.0
            self._apply_frame()
        self._playing = True
        self._update_play_button()
        self._timer.start()

    def _tick(self) -> None:
        if not self._playing:
            return
        self._playhead += (self._timer.interval() / 1000.0) * self._speed()
        if self._playhead >= self._duration:
            self._playhead = self._duration
            self._playing = False
            self._timer.stop()
            self._update_play_button()
        self._apply_frame()
        self._update_progress()

    def _apply_frame(self) -> None:
        if self._mode == "ops":
            if self._current_text is None or self._playhead < self._last_playhead:
                text = self._initial_text
                self._op_index = 0
            else:
                text = self._current_text
            while (
                self._op_index < len(self._ops)
                and self._ops[self._op_index]["t"] <= self._playhead + 1e-9
            ):
                op = self._ops[self._op_index]
                position = max(0, min(op["pos"], len(text)))
                remove = max(0, op["remove"])
                text = text[:position] + op["insert"] + text[position + remove:]
                self._op_index += 1
            self._last_playhead = self._playhead
            frame_text = text
        else:
            if not self._frames:
                return
            frame_text = self._frames[0]["text"]
            for frame in self._frames:
                if frame["t"] <= self._playhead + 1e-9:
                    frame_text = frame["text"]
                else:
                    break
        if frame_text == self._current_text:
            return
        self._current_text = frame_text
        scrollbar = self.text.verticalScrollBar()
        at_bottom = scrollbar.value() >= scrollbar.maximum() - 2
        previous_scroll = scrollbar.value()
        self.text.setPlainText(frame_text)
        if at_bottom:
            scrollbar.setValue(scrollbar.maximum())
        else:
            scrollbar.setValue(min(previous_scroll, scrollbar.maximum()))

    def _update_progress(self) -> None:
        self._updating_progress = True
        if self._duration > 0.0:
            self.progress.setValue(int(round(self._playhead / self._duration * 1000)))
        else:
            self.progress.setValue(0)
        self._updating_progress = False
        self.time_label.setText(
            f"{_format_elapsed(self._playhead)} / {_format_elapsed(self._duration)}"
        )

    def _seek_from_slider(self, value: int) -> None:
        if self._updating_progress or self._legacy or self._duration <= 0.0:
            return
        self._playhead = self._duration * (value / 1000.0)
        self._apply_frame()
        self.time_label.setText(
            f"{_format_elapsed(self._playhead)} / {_format_elapsed(self._duration)}"
        )


class FloatingNote(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.settings = QSettings(ORGANIZATION, SETTINGS_APP_NAME)
        _set_language(_load_language(self.settings))
        self._drag_origin: Optional[QPoint] = None
        self._window_origin = QPoint()
        self._is_expanded = False
        self._animating = False
        self._animation: Optional[QPropertyAnimation] = None
        self._last_panel_size = QSize(PANEL_SIZE)
        self._note_size = QSize(PANEL_SIZE)
        self._active_view = "notes"
        self._reduced_motion = _reduced_motion_requested()
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(280)
        self._save_timer.timeout.connect(self._save_note)
        self._hn_ops: list[dict] = []
        self._hn_initial_text = ""
        self._hn_started_at: Optional[datetime] = None
        self._hn_shadow = ""
        self._hn_suspended = True
        self._overlay_refresher: Optional[Callable[[], None]] = None
        self._overlay_focuser: Optional[Callable[[], None]] = None
        self._overlay_timer = QTimer(self)
        self._overlay_timer.setSingleShot(True)
        self._overlay_timer.setInterval(120)
        self._overlay_timer.timeout.connect(self._apply_overlay)
        self._pointer_inside = False
        self._hover_focus_timer = QTimer(self)
        self._hover_focus_timer.setInterval(120)
        self._hover_focus_timer.timeout.connect(self._check_pointer_hover)
        self._hover_focus_timer.start()

        self.setWindowTitle("HoryNotes")
        self.setWindowIcon(QIcon(APP_ICON_PATH))
        self._hide_from_task_switcher = self.settings.value(
            "hideFromTaskSwitcher", False, type=bool
        )
        self._apply_window_flags()
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setObjectName("floating-note")
        self.setFixedSize(BUBBLE_SIZE, BUBBLE_SIZE)

        self.bubble = Bubble(self)
        self.bubble.clicked.connect(self.expand)
        self.bubble.pressed.connect(self._begin_drag)
        self.bubble.dragged.connect(self._move_from_global)
        self.bubble.released.connect(self._finish_drag)

        self.panel = self._build_panel()
        self.stack = QStackedLayout(self)
        self.stack.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        self.stack.setContentsMargins(0, 0, 0, 0)
        self.stack.addWidget(self.bubble)
        self.stack.addWidget(self.panel)
        self.stack.setCurrentWidget(self.bubble)

        self._load_note()
        self._restore_position()
        self._last_panel_size = self._load_panel_size()
        self._note_size = QSize(self._last_panel_size)

        self._toggle_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Space"), self)
        self._toggle_shortcut.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self._toggle_shortcut.activated.connect(self.toggle)

        self._task_switcher_shortcut = QShortcut(QKeySequence("Ctrl+Alt+Shift+H"), self)
        self._task_switcher_shortcut.setContext(Qt.ShortcutContext.ApplicationShortcut)
        self._task_switcher_shortcut.activated.connect(self._toggle_task_switcher_visibility)

        escape = QShortcut(QKeySequence("Escape"), self)
        escape.setContext(Qt.ShortcutContext.WindowShortcut)
        escape.activated.connect(self._handle_escape)

    def _build_panel(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName("panel")
        panel.setMinimumSize(PANEL_MIN_SIZE)
        panel.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Ignored,
        )

        outer = QVBoxLayout(panel)
        outer.setContentsMargins(6, 6, 6, 5)
        outer.setSpacing(4)

        header = DragSurface(panel)
        header.setObjectName("header")
        header.setMinimumHeight(23)
        header.pressed.connect(self._begin_drag)
        header.dragged.connect(self._move_from_global)
        header.released.connect(self._finish_drag)
        header.tripleClicked.connect(self._toggle_task_switcher_visibility)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(3)

        brand_mark = QLabel(header)
        brand_mark.setFixedSize(16, 16)
        brand_mark.setPixmap(QIcon(APP_ICON_PATH).pixmap(16, 16))
        header_layout.addWidget(brand_mark)
        self.brand_mark = brand_mark

        heading = QLabel("HoryNotes", header)
        heading.setObjectName("heading")
        heading.setFont(_ui_font(8, QFont.Weight.DemiBold))
        heading.setAccessibleName("HoryNotes")
        header_layout.addWidget(heading)
        self.heading = heading

        minimize = QToolButton()
        minimize.setObjectName("minimize-button")
        minimize.setText("—")
        minimize.clicked.connect(self.collapse)
        self.minimize_button = minimize

        done = QToolButton()
        done.setObjectName("done-button")
        done.setEnabled(False)
        done.clicked.connect(self._complete_match)
        self.done_button = done

        menu = QToolButton()
        menu.setObjectName("menu-button")
        menu.setText("☰")
        menu.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu_menu = QMenu(menu)
        history_action = QAction(menu_menu)
        history_action.triggered.connect(self._show_history)
        tasks_action = QAction(menu_menu)
        tasks_action.triggered.connect(self._show_skeld_tasks)
        open_hn_action = QAction(menu_menu)
        open_hn_action.triggered.connect(self._open_hn_file)
        menu_menu.addAction(history_action)
        menu_menu.addAction(tasks_action)
        menu_menu.addAction(open_hn_action)
        menu_menu.addSeparator()
        language_menu = QMenu(menu_menu)
        self.language_group = QActionGroup(self)
        self.language_group.setExclusive(True)
        self.language_actions: dict[str, QAction] = {}
        for code in APP_LANGUAGES:
            language_action = QAction(LANGUAGE_NAMES[code], language_menu)
            language_action.setCheckable(True)
            language_action.setData(code)
            language_action.triggered.connect(
                lambda checked=False, language=code: self._change_language(language)
            )
            self.language_group.addAction(language_action)
            language_menu.addAction(language_action)
            self.language_actions[code] = language_action
        menu_menu.addMenu(language_menu)
        menu.setMenu(menu_menu)
        self.menu_button = menu
        self.menu = menu_menu
        self.language_menu = language_menu
        self.history_action = history_action
        self.tasks_action = tasks_action
        self.open_hn_action = open_hn_action

        close = QToolButton()
        close.setObjectName("close-button")
        close.setText("×")
        close.clicked.connect(self._on_close_or_back)
        self.close_button = close

        header_layout.addWidget(done)
        header_layout.addStretch(1)
        header_layout.addWidget(menu)
        header_layout.addWidget(minimize)
        header_layout.addWidget(close)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        outer.addWidget(header)

        self.editor = QTextEdit(panel)
        self.editor.setObjectName("editor")
        self.editor.setAcceptRichText(False)
        self.editor.setTabChangesFocus(False)
        self.editor.setFont(_ui_font(12))
        palette = self.editor.palette()
        palette.setColor(QPalette.ColorRole.Text, QColor("#E9E3D7"))
        palette.setColor(QPalette.ColorRole.PlaceholderText, QColor("#A49D8E"))
        self.editor.setPalette(palette)
        self.editor.document().contentsChange.connect(self._record_hn_change)
        self.editor.textChanged.connect(self._schedule_save)
        self.editor.textChanged.connect(self._update_done_enabled)
        outer.addWidget(self.editor, 1)
        self.tasks_panel = SkeldTasksPanel(panel)
        self.tasks_panel.setVisible(False)
        outer.addWidget(self.tasks_panel, 1)
        self.history_panel = MatchHistoryPanel(
            panel,
            [],
            self._remove_history_entry,
            self._open_history_hn,
        )
        self.history_panel.setVisible(False)
        outer.addWidget(self.history_panel, 1)
        self.hn_panel = HnViewerPanel(panel)
        self.hn_panel.setVisible(False)
        outer.addWidget(self.hn_panel, 1)
        self.resize_handle = ResizeHandle(self, panel)
        self._apply_language()
        return panel

    def _apply_language(self) -> None:
        self.brand_mark.setAccessibleName(_t("brand_symbol"))
        self.heading.setToolTip(_t("heading_tooltip"))
        self.minimize_button.setToolTip(_t("minimize_tip"))
        self.minimize_button.setAccessibleName(_t("minimize_a11y"))
        self.menu_button.setToolTip(_t("menu_tip"))
        self.menu_button.setAccessibleName(_t("menu_a11y"))
        self.history_action.setText(_t("menu_history"))
        self.tasks_action.setText(_t("menu_tasks"))
        self.open_hn_action.setText(_t("menu_open_hn"))
        self.language_menu.setTitle(_t("menu_language"))
        for code, action in self.language_actions.items():
            action.setChecked(code == _LANGUAGE)
        self.done_button.setText(_t("done_text"))
        self.done_button.setToolTip(_t("done_tip"))
        self.done_button.setAccessibleName(_t("done_a11y"))
        self.close_button.setToolTip(_t("close_tip"))
        self.close_button.setAccessibleName(_t("close_a11y"))
        self.editor.setPlaceholderText(_t("editor_placeholder"))
        self.bubble.retranslate()
        self.resize_handle.retranslate()
        self.tasks_panel.retranslate()
        self.history_panel.retranslate()
        self.hn_panel.retranslate()
        self._apply_view_visibility()

    def _change_language(self, code: str) -> None:
        normalized = _normalize_language(code)
        if not normalized or normalized == _LANGUAGE:
            return
        _set_language(normalized)
        self.settings.setValue(LANGUAGE_SETTING, normalized)
        self.settings.sync()
        self._apply_language()

    def _apply_window_flags(self) -> None:
        window_type = (
            Qt.WindowType.Tool
            if self._hide_from_task_switcher
            else Qt.WindowType.Window
        )
        self.setWindowFlags(
            window_type
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

    def _toggle_task_switcher_visibility(self) -> None:
        was_visible = self.isVisible()
        geometry = self.geometry()
        self._hide_from_task_switcher = not self._hide_from_task_switcher
        self.settings.setValue("hideFromTaskSwitcher", self._hide_from_task_switcher)
        self._apply_window_flags()
        self.setGeometry(geometry)
        if was_visible:
            self.show()
            self.raise_()
            QTimer.singleShot(0, self._raise_again)

    def _raise_again(self) -> None:
        if self.isVisible():
            self.raise_()
            self._refresh_overlay()

    def _update_header_actions(self) -> None:
        if not hasattr(self, "heading"):
            return
        self.heading.setVisible(not (self._is_expanded and self.width() < 260))

    def _show_skeld_tasks(self) -> None:
        self._switch_view("tasks")

    def _show_notes(self) -> None:
        self._switch_view("notes")

    def _on_close_or_back(self) -> None:
        if self._active_view == "notes":
            self.close()
        else:
            self._show_notes()

    def _handle_escape(self) -> None:
        if self._active_view != "notes":
            self._show_notes()
        else:
            self.collapse()

    def _switch_view(self, view: str) -> None:
        if self._animating:
            return
        if view == "history":
            self.history_panel.set_entries(self._load_history())
        if self._active_view == view:
            return
        if self._active_view == "hn":
            self.hn_panel.stop()
        self._active_view = view
        self._apply_view_visibility()
        if view == "notes":
            target_size = self._note_size
        elif view == "tasks":
            target_size = TASKS_VIEW_SIZE
        else:
            target_size = HISTORY_VIEW_SIZE
        self._resize_for_view(target_size)
        if view == "notes":
            self.editor.setFocus()
        self._refresh_overlay()

    def _show_hn(self, content: str, title: str = "") -> None:
        if self._animating:
            return
        self.hn_panel.load(content, title)
        if self._active_view == "hn":
            return
        self._active_view = "hn"
        self._apply_view_visibility()
        self._resize_for_view(HN_VIEW_SIZE)
        self._refresh_overlay()

    def _apply_view_visibility(self) -> None:
        notes = self._active_view == "notes"
        self.editor.setVisible(notes)
        self.tasks_panel.setVisible(self._active_view == "tasks")
        self.history_panel.setVisible(self._active_view == "history")
        self.hn_panel.setVisible(self._active_view == "hn")
        if hasattr(self, "resize_handle"):
            self.resize_handle.setVisible(notes)
        if hasattr(self, "close_button"):
            if notes:
                self.close_button.setText("×")
                self.close_button.setToolTip(_t("close_tip"))
                self.close_button.setAccessibleName(_t("close_a11y"))
            else:
                self.close_button.setText("←")
                self.close_button.setToolTip(_t("back_tip"))
                self.close_button.setAccessibleName(_t("back_a11y"))

    def _resize_for_view(self, size: QSize) -> None:
        target_size = self._size_limited_to_screen(size)
        self._last_panel_size = QSize(target_size)
        self.setMaximumSize(
            QSize(
                max(self.width(), target_size.width()),
                max(self.height(), target_size.height()),
            )
        )
        target = QRect(self._clamp_position(self.pos(), target_size), target_size)
        start = QRect(self.pos(), self.size())
        if start == target:
            self._finish_view_resize()
            return
        self._animate_geometry(start, target, self._finish_view_resize)

    def _finish_view_resize(self) -> None:
        self._last_panel_size = QSize(self.size())
        self._update_header_actions()
        self._save_position()
        self._refresh_overlay()

    def set_global_shortcut_active(self, active: bool) -> None:
        """Avoid toggling twice when X11 receives the global accelerator."""
        self._toggle_shortcut.setEnabled(not active)
        self._task_switcher_shortcut.setEnabled(not active)

    def set_overlay_refresher(self, refresher: Callable[[], None]) -> None:
        self._overlay_refresher = refresher

    def set_overlay_focuser(self, focuser: Callable[[], None]) -> None:
        self._overlay_focuser = focuser

    def _refresh_overlay(self) -> None:
        if self._overlay_refresher is not None:
            self._overlay_timer.start()

    def _apply_overlay(self) -> None:
        if self._overlay_refresher is not None:
            self._overlay_refresher()

    def _check_pointer_hover(self) -> None:
        if not self.isVisible():
            self._pointer_inside = False
            return
        inside = self.frameGeometry().contains(QCursor.pos())
        if not inside:
            self._pointer_inside = False
            return
        if self._pointer_inside:
            return
        self._pointer_inside = True
        self._focus_from_hover()

    def _focus_from_hover(self) -> None:
        self.raise_()
        if not self.isActiveWindow():
            self.activateWindow()
        if self._overlay_focuser is not None:
            self._overlay_focuser()

    def _load_history(self) -> list[dict[str, str]]:
        stored = self.settings.value(MATCH_HISTORY_SETTING, [])
        if not isinstance(stored, list):
            return []
        entries: list[dict[str, str]] = []
        for entry in stored:
            if not isinstance(entry, dict):
                continue
            note = entry.get("note")
            saved_at = entry.get("savedAt")
            if isinstance(note, str) and isinstance(saved_at, str):
                parsed = {"note": note, "savedAt": saved_at}
                hn = entry.get("hn")
                if isinstance(hn, str):
                    parsed["hn"] = hn
                entries.append(parsed)
        return entries

    def _complete_match(self) -> None:
        raw_note = self.editor.toPlainText()
        note = raw_note.strip()
        if not note:
            self._show_done_feedback("—", _t("feedback_nothing"))
            return
        saved_at = _format_saved_at(datetime.now().astimezone())
        entries = self._load_history()
        entries.insert(
            0,
            {
                "note": note,
                "savedAt": saved_at,
                "hn": _render_hn_document(
                    self._hn_ops,
                    self._hn_initial_text,
                    self._hn_started_at,
                    saved_at,
                    raw_note,
                ),
            },
        )
        self.settings.setValue(MATCH_HISTORY_SETTING, entries)
        self._hn_suspended = True
        self.editor.clear()
        self._hn_suspended = False
        self._hn_ops = []
        self._hn_initial_text = ""
        self._hn_started_at = None
        self._hn_shadow = ""
        self._save_note()
        self.settings.sync()
        self._show_done_feedback(_t("feedback_saved"), _t("feedback_archived"))

    def _update_done_enabled(self) -> None:
        has_note = bool(self.editor.toPlainText().strip())
        self.done_button.setEnabled(has_note)
        self.bubble.set_has_active_note(has_note)

    def _show_done_feedback(self, symbol: str, tooltip: str) -> None:
        self.done_button.setText(symbol)
        self.done_button.setToolTip(tooltip)

        def reset() -> None:
            self.done_button.setText(_t("done_text"))
            self.done_button.setToolTip(_t("done_tip"))

        QTimer.singleShot(1100, reset)

    def _show_history(self) -> None:
        self._switch_view("history")

    def _open_history_hn(self, entry: dict) -> None:
        self._show_hn(str(entry.get("hn", "")), str(entry.get("savedAt", "")))

    def _open_hn_file(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self.window(),
            _t("open_hn_dialog_title"),
            "",
            _t("open_hn_filter"),
        )
        if not filename:
            return
        try:
            with open(filename, "r", encoding="utf-8") as exported:
                content = exported.read()
        except OSError as error:
            QMessageBox.warning(
                self.window(), _t("error_open_title"), f"{_t('error_open_body')}\n\n{error}"
            )
            return
        self._show_hn(content, os.path.basename(filename))

    def _remove_history_entry(self, index: int) -> None:
        entries = self._load_history()
        if not 0 <= index < len(entries):
            return
        del entries[index]
        self.settings.setValue(MATCH_HISTORY_SETTING, entries)
        self.settings.sync()

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API
        super().resizeEvent(event)
        if self._is_expanded:
            self.panel.setGeometry(self.rect())
            self._update_header_actions()
        if hasattr(self, "resize_handle") and self._is_expanded:
            self.resize_handle.move(
                self.panel.width() - self.resize_handle.width(),
                self.panel.height() - self.resize_handle.height(),
            )
        if self._is_expanded and not self._animating:
            self._last_panel_size = QSize(self.size())
            if self._active_view == "notes":
                self._note_size = QSize(self.size())
                self._save_panel_size()

    def _schedule_save(self) -> None:
        self._save_timer.start()

    def _save_note(self) -> None:
        self.settings.setValue("note", self.editor.toPlainText())
        if self._hn_started_at is not None and self._hn_ops:
            self.settings.setValue(
                HN_SESSION_SETTING,
                {
                    "startedAt": self._hn_started_at.isoformat(),
                    "initialText": self._hn_initial_text,
                    "ops": self._hn_ops,
                },
            )
        else:
            self.settings.remove(HN_SESSION_SETTING)
        self.settings.sync()

    def _load_note(self) -> None:
        self._hn_suspended = True
        self.editor.setPlainText(str(self.settings.value("note", "")))
        self._hn_suspended = False
        self._hn_shadow = self.editor.toPlainText()
        self._load_hn_session()

    def _load_hn_session(self) -> None:
        stored = self.settings.value(HN_SESSION_SETTING)
        if not isinstance(stored, dict):
            return
        started_at = stored.get("startedAt")
        raw_ops = stored.get("ops")
        if not isinstance(started_at, str) or not isinstance(raw_ops, list):
            return
        try:
            parsed_start = datetime.fromisoformat(started_at)
        except ValueError:
            return
        ops: list[dict] = []
        for raw in raw_ops:
            if not isinstance(raw, dict):
                continue
            insert = raw.get("insert", "")
            if not isinstance(insert, str):
                continue
            try:
                timestamp = max(0.0, float(raw.get("t", 0.0)))
                position = max(0, int(raw.get("pos", 0)))
                remove = max(0, int(raw.get("remove", 0)))
            except (TypeError, ValueError):
                continue
            ops.append({"t": timestamp, "pos": position, "remove": remove, "insert": insert})
        if ops:
            self._hn_started_at = parsed_start
            self._hn_ops = ops
            initial = stored.get("initialText", "")
            self._hn_initial_text = initial if isinstance(initial, str) else ""

    def _record_hn_change(self, position: int, chars_removed: int, chars_added: int) -> None:
        if self._hn_suspended:
            return
        new_text = self.editor.toPlainText()
        previous_text = self._hn_shadow
        self._hn_shadow = new_text
        if new_text == previous_text or (not chars_removed and not chars_added):
            return
        now = datetime.now()
        if self._hn_started_at is None:
            self._hn_started_at = now
            self._hn_initial_text = previous_text
        elapsed = max(0.001, (now - self._hn_started_at).total_seconds())
        inserted = new_text[position:position + chars_added] if chars_added else ""
        self._hn_ops.append(
            {
                "t": elapsed,
                "pos": max(0, position),
                "remove": max(0, chars_removed),
                "insert": inserted,
            }
        )

    def _size_limited_to_screen(self, size: QSize) -> QSize:
        area = self._screen_area()
        if area is None:
            return QSize(size)
        return QSize(min(size.width(), area.width()), min(size.height(), area.height()))

    def _load_panel_size(self) -> QSize:
        stored = self.settings.value(PANEL_SIZE_SETTING)
        if not isinstance(stored, QSize) or not stored.isValid():
            return self._size_limited_to_screen(PANEL_SIZE)
        if (
            stored.width() < PANEL_MIN_SIZE.width()
            or stored.height() < PANEL_MIN_SIZE.height()
        ):
            return self._size_limited_to_screen(PANEL_SIZE)
        return self._size_limited_to_screen(stored)

    def _save_panel_size(self) -> None:
        size = self._size_limited_to_screen(self._note_size)
        if (
            size.width() < PANEL_MIN_SIZE.width()
            or size.height() < PANEL_MIN_SIZE.height()
        ):
            size = self._size_limited_to_screen(PANEL_SIZE)
        self.settings.setValue(PANEL_SIZE_SETTING, size)
        self.settings.sync()

    def _restore_position(self) -> None:
        position: Optional[QPoint] = None
        x_value = self.settings.value("positionX")
        y_value = self.settings.value("positionY")
        try:
            if x_value is not None and y_value is not None:
                position = QPoint(int(x_value), int(y_value))
        except (TypeError, ValueError):
            position = None
        if position is None:
            stored = self.settings.value("position")
            if isinstance(stored, QPoint):
                position = stored
            elif isinstance(stored, (list, tuple)) and len(stored) == 2:
                try:
                    position = QPoint(int(stored[0]), int(stored[1]))
                except (TypeError, ValueError):
                    position = None
            elif isinstance(stored, str) and "," in stored:
                parts = stored.split(",", 1)
                try:
                    position = QPoint(int(parts[0]), int(parts[1]))
                except (TypeError, ValueError):
                    position = None
        if position is not None:
            self.move(self._clamp_position(position, QSize(BUBBLE_SIZE, BUBBLE_SIZE)))
            return

        screen = QApplication.primaryScreen()
        if screen is None:
            self.move(24, 24)
            return
        area = screen.availableGeometry()
        self.move(area.right() - BUBBLE_SIZE - 24, area.bottom() - BUBBLE_SIZE - 24)

    def _screen_area(self):
        screen = QApplication.screenAt(self.frameGeometry().center())
        if screen is None:
            screen = QApplication.primaryScreen()
        return screen.availableGeometry() if screen else None

    def _clamp_position(self, position: QPoint, size: QSize) -> QPoint:
        area = self._screen_area()
        if area is None:
            return position
        max_x = max(area.left(), area.right() - size.width() + 1)
        max_y = max(area.top(), area.bottom() - size.height() + 1)
        return QPoint(
            max(area.left(), min(position.x(), max_x)),
            max(area.top(), min(position.y(), max_y)),
        )

    def _begin_drag(self, global_position: QPoint) -> None:
        self.raise_()
        self._drag_origin = global_position
        self._window_origin = self.frameGeometry().topLeft()

    def _move_from_global(self, global_position: QPoint) -> None:
        if self._drag_origin is None:
            self._begin_drag(global_position)
        delta = global_position - self._drag_origin
        self.move(self._clamp_position(self._window_origin + delta, self.size()))

    def _finish_drag(self) -> None:
        if self._drag_origin is not None:
            self._save_position(sync=True)
        self._drag_origin = None

    def _save_position(self, sync: bool = False) -> None:
        # Both states now share their top-left corner, so restoring this
        # position also restores the exact origin of the morph animation.
        position = self.pos()
        self.settings.setValue("position", position)
        self.settings.setValue("positionX", position.x())
        self.settings.setValue("positionY", position.y())
        if sync:
            self.settings.sync()

    def moveEvent(self, event) -> None:  # noqa: N802 - Qt API
        # Native Wayland moves update the top-level window directly, so keep
        # the latest location even if the compositor consumes the final drag
        # event before it reaches the child surface.
        if self._drag_origin is not None and not self._animating:
            self._save_position()
        super().moveEvent(event)

    def toggle(self) -> None:
        if self._animating:
            return
        self.raise_()
        self.expand() if not self._is_expanded else self.collapse()

    def expand(self) -> None:
        if self._is_expanded or self._animating:
            return

        self.raise_()
        self.activateWindow()

        # Keep the upper-left corner fixed: the bubble becomes the upper-left
        # tip of the editor instead of expanding away from its lower-right.
        start = QRect(self.pos(), QSize(BUBBLE_SIZE, BUBBLE_SIZE))
        target_position = self._clamp_position(start.topLeft(), self._last_panel_size)
        target = QRect(target_position, self._last_panel_size)
        self._is_expanded = True
        self.setMinimumSize(BUBBLE_SIZE, BUBBLE_SIZE)
        self.setMaximumSize(self._last_panel_size)
        self.stack.setCurrentWidget(self.panel)
        self._animate_geometry(start, target, self._finish_expand)

    def _finish_expand(self) -> None:
        self._update_header_actions()
        if self._active_view == "notes":
            self.editor.setFocus()

    def collapse(self) -> None:
        if not self._is_expanded or self._animating:
            return

        # Collapse into the same upper-left tip used to open the panel.
        start = QRect(self.pos(), self.size())
        self.setMinimumSize(BUBBLE_SIZE, BUBBLE_SIZE)
        self.setMaximumSize(self.size())
        target_position = self._clamp_position(
            start.topLeft(),
            QSize(BUBBLE_SIZE, BUBBLE_SIZE),
        )
        target = QRect(target_position, QSize(BUBBLE_SIZE, BUBBLE_SIZE))
        self._animate_geometry(start, target, self._finish_collapse)

    def _animate_geometry(self, start: QRect, target: QRect, finished) -> None:
        if self._animation is not None:
            self._animation.stop()

        self._animating = True
        self.setGeometry(start)
        animation = QPropertyAnimation(self, b"geometry", self)
        animation.setDuration(1 if self._reduced_motion else 520)
        animation.setStartValue(start)
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.Type.InOutCubic)

        def on_finished() -> None:
            self._animating = False
            self._animation = None
            finished()

        animation.finished.connect(on_finished)
        self._animation = animation
        animation.start()

    def _finish_collapse(self) -> None:
        self.stack.setCurrentWidget(self.bubble)
        self._is_expanded = False
        self.hn_panel.stop()
        self._active_view = "notes"
        self._apply_view_visibility()
        self._last_panel_size = QSize(self._note_size)
        self._save_position(sync=True)
        self.setFixedSize(BUBBLE_SIZE, BUBBLE_SIZE)
        self.bubble.setFocus()

    def keyPressEvent(self, event) -> None:  # noqa: N802 - Qt API
        if event.key() == Qt.Key.Key_Escape and self._is_expanded:
            self._handle_escape()
            event.accept()
            return
        super().keyPressEvent(event)

    def showEvent(self, event) -> None:  # noqa: N802 - Qt API
        super().showEvent(event)
        # Re-raise after the platform window exists, while keeping focus
        # untouched so the note does not steal typing from other apps.
        self.raise_()
        if not self._is_expanded:
            self.bubble.setFocus()
        QTimer.singleShot(0, self.raise_)
        QTimer.singleShot(180, self._refresh_overlay)
        QTimer.singleShot(900, self._refresh_overlay)

    def closeEvent(self, event) -> None:  # noqa: N802 - Qt API
        if QApplication.activeModalWidget() is not None:
            event.ignore()
            return
        if self._animation is not None:
            self._animation.stop()
        self._save_timer.stop()
        self._save_note()
        self._save_panel_size()
        self._save_position(sync=True)
        event.accept()


APP_STYLE = """
QWidget#floating-note {
    background: transparent;
}

QFrame#panel {
    /* Anchors: #14120B (editor), #2B2923 (panel), #1B1913 (header/bubble). */
    background: #2B2923;
    border: 1px solid #514D43;
    border-radius: 22px;
}

QFrame#header {
    background: #1B1913;
    border: 1px solid #514D43;
    border-radius: 14px;
}

QLabel#heading {
    color: #A99A7A;
    letter-spacing: 1px;
}

QToolButton#menu-button, QToolButton#minimize-button, QToolButton#close-button {
    border: 1px solid transparent;
    border-radius: 11px;
    color: #E9E3D7;
    font-size: 14px;
    font-weight: 500;
    min-width: 24px;
    max-width: 24px;
    min-height: 24px;
    max-height: 24px;
    padding: 0;
}

QToolButton#menu-button,
QToolButton#minimize-button {
    background: #3B392F;
}

QToolButton#menu-button::menu-indicator {
    image: none;
    width: 0;
}

QToolButton#menu-button:hover,
QToolButton#minimize-button:hover {
    background: #514D43;
    border-color: #C4BBAA;
}

QToolButton#menu-button:pressed,
QToolButton#minimize-button:pressed {
    background: #1B1913;
}

QToolButton#close-button {
    background: #3B392F;
    color: #D1C5B5;
}

QToolButton#close-button:hover {
    background: #514D43;
    border-color: #D1C5B5;
}

QToolButton#close-button:pressed {
    background: #1B1913;
}

QToolButton#done-button {
    background: #47503A;
    color: #EDF0DD;
    border: 1px solid transparent;
    border-radius: 5px;
    font-size: 9px;
    font-weight: 700;
    min-width: 44px;
    min-height: 24px;
    padding: 0 8px;
}

QToolButton#done-button:hover {
    background: #5F6D4B;
    border-color: #D8E6B3;
}

QToolButton#done-button:pressed {
    background: #313A28;
}

QToolButton#done-button:disabled {
    background: #2D3028;
    color: #717766;
}

QToolButton#menu-button:focus,
QToolButton#done-button:focus,
QToolButton#minimize-button:focus,
QToolButton#close-button:focus {
    border-color: #C4BBAA;
}

QWidget#tasks-view, QWidget#history-view, QWidget#hn-viewer {
    background: transparent;
}

QLabel#hn-title {
    color: #E9E3D7;
}

QLabel#hn-subtitle, QLabel#hn-time {
    color: #B8B09F;
}

QToolButton#hn-play-button {
    color: #E9E3D7;
    background: #3B392F;
    border: 1px solid #514D43;
    border-radius: 8px;
    font-size: 12px;
    min-width: 28px;
    min-height: 26px;
    padding: 0 6px;
}

QToolButton#hn-play-button:hover {
    background: #514D43;
    border-color: #C4BBAA;
}

QToolButton#hn-play-button:focus {
    border-color: #C4BBAA;
}

QToolButton#hn-play-button:pressed {
    background: #1B1913;
}

QToolButton#hn-play-button:disabled {
    color: #717766;
    background: #2D3028;
    border-color: #3B392F;
}

QComboBox#hn-speed-selector {
    color: #E9E3D7;
    background: #242118;
    border: 1px solid #7A7466;
    border-radius: 8px;
    font-size: 10px;
    font-weight: 600;
    min-width: 56px;
    min-height: 26px;
    padding: 2px 20px 2px 8px;
}

QComboBox#hn-speed-selector:hover, QComboBox#hn-speed-selector:focus {
    border-color: #C4BBAA;
}

QComboBox#hn-speed-selector::drop-down {
    border: none;
    width: 16px;
}

QSlider#hn-progress::groove:horizontal {
    height: 4px;
    background: #3B392F;
    border-radius: 2px;
}

QSlider#hn-progress::handle:horizontal {
    background: #A99A7A;
    width: 12px;
    margin: -4px 0;
    border-radius: 6px;
}

QSlider#hn-progress:focus::handle:horizontal {
    background: #E9E3D7;
}

QTextEdit#hn-text {
    color: #E9E3D7;
    background: #14120B;
    border: 1px solid #7A7466;
    border-radius: 14px;
    padding: 9px 10px;
    selection-background-color: #514D43;
    selection-color: #E9E3D7;
    font-size: 13px;
}

QFrame#task-view-switcher {
    background: #242118;
    border: none;
    border-radius: 9px;
}

QToolButton#task-view-button {
    color: #B8B09F;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    font-size: 10px;
    font-weight: 600;
    min-height: 26px;
    padding: 3px 9px;
}

QToolButton#task-view-button:hover {
    color: #E9E3D7;
    background: #2B2923;
}

QToolButton#task-view-button:focus {
    border-color: #C4BBAA;
}

QToolButton#task-view-button:checked {
    color: #E9E3D7;
    background: #3B392F;
}

QMenu {
    background: #242118;
    border: 1px solid #514D43;
    border-radius: 9px;
    color: #E9E3D7;
    padding: 4px;
}

QMenu::item {
    border-radius: 6px;
    padding: 6px 18px 6px 9px;
}

QMenu::item:selected {
    background: #C4BBAA;
    color: #1B1913;
}

QLabel#tasks-title {
    color: #E9E3D7;
}

QLabel#tasks-subtitle, QLabel#task-section-detail {
    color: #B8B09F;
}

QComboBox#map-selector {
    color: #E9E3D7;
    background: #242118;
    border: 1px solid #7A7466;
    border-radius: 9px;
    font-size: 10px;
    font-weight: 600;
    min-width: 112px;
    min-height: 26px;
    padding: 3px 22px 3px 9px;
}

QComboBox#map-selector:hover, QComboBox#map-selector:focus {
    border-color: #C4BBAA;
}

QComboBox#map-selector::drop-down {
    border: none;
    width: 18px;
}

QComboBox#map-selector QAbstractItemView {
    color: #E9E3D7;
    background: #242118;
    border: 1px solid #514D43;
    selection-background-color: #C4BBAA;
    selection-color: #1B1913;
    outline: none;
}

QLabel#history-title {
    color: #E9E3D7;
}

QLabel#history-subtitle, QLabel#history-entry-date, QLabel#history-empty {
    color: #B8B09F;
}

QToolButton#history-export-all-button, QToolButton#history-export-button,
QToolButton#history-export-hn-button, QToolButton#history-view-hn-button,
QToolButton#history-more-button {
    color: #E9E3D7;
    background: #3B392F;
    border: 1px solid #514D43;
    border-radius: 8px;
    font-size: 10px;
    font-weight: 600;
    padding: 5px 8px;
}

QToolButton#history-remove-button {
    color: #D9BBB3;
    background: #3C2C29;
    border: 1px solid #634039;
    border-radius: 8px;
    font-size: 10px;
    font-weight: 600;
    padding: 5px 8px;
}

QToolButton#history-export-all-button {
    padding-left: 9px;
    padding-right: 8px;
}

QToolButton#history-export-all-button:hover, QToolButton#history-export-button:hover,
QToolButton#history-export-hn-button:hover, QToolButton#history-view-hn-button:hover,
QToolButton#history-more-button:hover {
    background: #514D43;
    border-color: #C4BBAA;
}

QToolButton#history-export-all-button:focus, QToolButton#history-export-button:focus,
QToolButton#history-export-hn-button:focus, QToolButton#history-view-hn-button:focus,
QToolButton#history-more-button:focus {
    border-color: #C4BBAA;
}

QToolButton#history-remove-button:hover {
    color: #F0D0C7;
    background: #52352F;
    border-color: #8C5B50;
}

QToolButton#history-remove-button:focus {
    border-color: #E5C4BB;
}

QToolButton#history-export-all-button:pressed, QToolButton#history-export-button:pressed,
QToolButton#history-export-hn-button:pressed, QToolButton#history-view-hn-button:pressed,
QToolButton#history-more-button:pressed {
    background: #1B1913;
}

QToolButton#history-remove-button:pressed {
    background: #2E201E;
}

QToolButton#history-export-all-button:disabled {
    color: #717766;
    background: #2D3028;
    border-color: #3B392F;
}

QScrollArea#tasks-scroll {
    background: transparent;
    border: none;
}

QScrollArea#history-scroll {
    background: transparent;
    border: none;
}

QWidget#tasks-content {
    background: transparent;
}

QWidget#history-content {
    background: transparent;
}

QFrame#task-section {
    background: #242118;
    border: none;
    border-radius: 10px;
}

QFrame#history-entry {
    background: #1B1913;
    border: 1px solid #514D43;
    border-radius: 13px;
}

QFrame#history-entry:hover {
    background: #211F18;
    border-color: #777061;
}

QFrame#history-timeline-rail {
    background: transparent;
    border: none;
}

QLabel#history-timeline-marker {
    color: #B8D48A;
    font-size: 19px;
    line-height: 0.6;
}

QLabel#history-entry-note {
    color: #E9E3D7;
}

QLabel#task-section-title {
    color: #E9E3D7;
    letter-spacing: 0.3px;
}

QLabel#task-row {
    color: #D1C5B5;
    background: transparent;
    border: none;
    padding: 2px 0;
}

QLabel#task-row span {
    color: #B8D48A;
}

QLabel#task-row em {
    color: #A49D8E;
    font-style: normal;
}

QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 4px 0;
}

QScrollBar::handle:vertical {
    background: #514D43;
    border-radius: 4px;
    min-height: 28px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QTextEdit#editor {
    background: #14120B;
    border: 1px solid #7A7466;
    border-radius: 14px;
    padding: 9px 10px;
    selection-background-color: #514D43;
    selection-color: #E9E3D7;
    font-size: 13px;
    line-height: 1.35;
}

QTextEdit#editor:focus {
    border: 1px solid #C4BBAA;
}

"""


def _prefer_xwayland_for_window_management() -> None:
    """Use XWayland when available for keep-above and the global shortcut."""
    if os.environ.get("HORYHOURS_NATIVE_WAYLAND") == "1":
        return
    platform = os.environ.get("QT_QPA_PLATFORM", "").lower()
    if platform and "xcb" not in platform:
        return
    if (
        os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
        and os.environ.get("DISPLAY")
    ):
        os.environ["QT_QPA_PLATFORM"] = "xcb"


def main() -> int:
    _prefer_xwayland_for_window_management()
    app = QApplication(sys.argv)
    app.setDesktopFileName("horynotes")
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION)
    app.setWindowIcon(QIcon(APP_ICON_PATH))
    app.setStyle("Fusion")
    app.setFont(_ui_font(10))
    app.setStyleSheet(APP_STYLE)

    note = FloatingNote()
    global_shortcut = GlobalShortcutListener()
    if global_shortcut.start():
        global_shortcut.triggered.connect(note.toggle)
        global_shortcut.taskSwitcherTriggered.connect(note._toggle_task_switcher_visibility)
        note.set_global_shortcut_active(True)
    app.aboutToQuit.connect(global_shortcut.stop)
    hyprland_overlay = HyprlandOverlay()
    if hyprland_overlay.start():
        hyprland_overlay.overlayRequested.connect(note._refresh_overlay)
        note.set_overlay_refresher(hyprland_overlay.ensure_on_top)
        note.set_overlay_focuser(hyprland_overlay.focus)
    app.aboutToQuit.connect(hyprland_overlay.stop)
    note.show()

    shutdown_requested = False

    def _handle_sigint(signum, frame) -> None:
        del signum, frame
        nonlocal shutdown_requested
        shutdown_requested = True

    def _process_sigint() -> None:
        if not shutdown_requested:
            return
        signal_timer.stop()
        note.close()
        app.quit()

    signal.signal(signal.SIGINT, _handle_sigint)
    signal_timer = QTimer()
    signal_timer.setInterval(100)
    signal_timer.timeout.connect(_process_sigint)
    signal_timer.start()

    if "--smoke-test" in sys.argv:
        QTimer.singleShot(80, app.quit)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
