import os
from db import resource_path

from PySide6.QtWidgets import (
    QMainWindow, QLabel, QLineEdit, QWidget,
    QComboBox, QStatusBar, QToolButton,
    QDialogButtonBox, QFileDialog, QMessageBox
)
from PySide6.QtCore import QSize, QRect, Signal
from PySide6.QtGui import QIcon
from sqlite3 import IntegrityError

from db import Database
from satcfdi.models.rfc import RFC

import base64
import hashlib

STYLESHEET = """
QMainWindow {
    background-color: #f0f8fc;
}
QWidget#centralwidget {
    background-color: #f0f8fc;
}
QLabel, QPushButton, QLineEdit, QComboBox, QToolButton, QStatusBar {
    font-family: Segoe UI;
    font-size: 12px;
    color: #1b4965;
}
QLabel {
    background: transparent;
    border: none;
}

/* ── Inputs ── */
QLineEdit, QComboBox {
    background-color: #ffffff;
    border: 1px solid #bee9e8;
    border-radius: 5px;
    padding: 2px 6px;
    min-height: 20px;
    color: #1b4965;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #5fa8d3;
}
QLineEdit:disabled {
    background: #eaf5f8;
    color: #7aafca;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    border: 1px solid #bee9e8;
    selection-background-color: #cae9ff;
    selection-color: #1b4965;
    outline: none;
}

/* ── Botones base ── */
QPushButton {
    background-color: #cae9ff;
    border: 1px solid #62b6cb;
    border-radius: 6px;
    padding: 4px 12px;
    color: #1b4965;
    font-weight: 500;
    min-width: 80px;
}
QPushButton:hover {
    background-color: #bee9e8;
    border-color: #5fa8d3;
}
QPushButton:pressed {
    background-color: #5fa8d3;
    color: #ffffff;
}
QPushButton:disabled {
    background-color: #eaf5f8;
    color: #7aafca;
    border-color: #bee9e8;
}

/* Botón OK (default) */
QPushButton:default {
    background-color: #1b4965;
    color: #cae9ff;
    border: none;
    font-weight: 600;
}
QPushButton:default:hover   { background-color: #163d55; }
QPushButton:default:pressed { background-color: #0f2d3f; }
QPushButton:default:disabled {
    background-color: #62b6cb;
    color: #cae9ff;
}

/* ── ToolButton (…) ── */
QToolButton {
    background-color: #cae9ff;
    border: 1px solid #62b6cb;
    border-radius: 5px;
    color: #1b4965;
    font-weight: 700;
    padding: 2px 5px;
}
QToolButton:hover {
    background-color: #bee9e8;
    border-color: #5fa8d3;
}

/* ── Status bar ── */
QStatusBar {
    background-color: #e0f3f8;
    color: #4a7c96;
    font-size: 11px;
    border-top: 1px solid #bee9e8;
}
QDialogButtonBox {
    background: transparent;
}
"""

# Directorio raíz donde se guardarán los ZIPs descargados por contribuyente
DIRECTORIO_CFDIS = "cfdis"

REGIMENES_FISCALES = [
    ("601", "601 - General de Ley Personas Morales"),
    ("603", "603 - Personas Morales con Fines no Lucrativos"),
    ("605", "605 - Sueldos y Salarios e Ingresos Asimilados"),
    ("606", "606 - Arrendamiento"),
    ("607", "607 - Enajenación o Adquisición de Bienes"),
    ("608", "608 - Demás ingresos"),
    ("610", "610 - Residentes en el Extranjero sin EP"),
    ("611", "611 - Ingresos por Dividendos"),
    ("612", "612 - Actividades Empresariales y Profesionales"),
    ("614", "614 - Ingresos por intereses"),
    ("616", "616 - Sin obligaciones fiscales"),
    ("621", "621 - Incorporación Fiscal"),
    ("622", "622 - Actividades Agrícolas, Ganaderas, Silvícolas y Pesqueras"),
    ("625", "625 - Actividades Empresariales con Plataformas Tecnológicas"),
    ("626", "626 - Régimen Simplificado de Confianza (RESICO)"),
]


class AltaRFC(QMainWindow):
    """Ventana para registrar o editar un contribuyente con sus archivos FIEL.

    Permite capturar RFC, nombre, régimen fiscal, rutas del certificado (.cer),
    llave privada (.key) y contraseña. Valida el formato del RFC en tiempo real
    y detecta si el contribuyente ya existe para ofrecer edición en lugar de alta.

    Al guardar exitosamente:
    - Crea la carpeta ./cfdis/{rfc}/ para almacenar futuros paquetes descargados.
    - Emite la señal contribuyente_guardado con el RFC guardado.

    Signals:
        contribuyente_guardado(str): Emitida tras INSERT o UPDATE exitoso,
            con el RFC como argumento.

    Attributes:
        db: Instancia de Database para persistir el contribuyente.
        modo: 'nuevo' para alta, 'editar' para actualización.
        cer_file_path: Ruta al archivo .cer seleccionado.
        key_file_path: Ruta al archivo .key seleccionado.
        rfc_objeto: Instancia de RFC validada; disponible después de valida_rfc.
    """

    contribuyente_guardado = Signal(str)

    def __init__(self, db: Database):
        """Construye y configura todos los widgets del formulario.

        Args:
            db: Instancia de Database ya conectada a data.db.
        """
        super().__init__()
        self.db = db
        self.modo = "nuevo"          # "nuevo" | "editar"
        self.cer_file_path = None
        self.key_file_path = None
        
        self.setWindowTitle("Datos del Contribuyente")
        self.setFixedSize(QSize(420, 370))
        self.setStyleSheet(STYLESHEET)

        self.centralwidget = QWidget(self)
        self.centralwidget.setObjectName("centralwidget")

        # ── RFC ──────────────────────────────────────────────
        self.lbl_rfc = QLabel("RFC", self.centralwidget)
        self.lbl_rfc.setGeometry(QRect(10, 20, 91, 25))

        self.txt_rfc = QLineEdit(self.centralwidget)
        self.txt_rfc.setGeometry(QRect(110, 20, 291, 28))
        self.txt_rfc.setMaxLength(13)
        self.txt_rfc.textEdited.connect(self.valida_rfc)

        self.lbl_rfc_error = QLabel("RFC incorrecto, revisar", self.centralwidget)
        self.lbl_rfc_error.setStyleSheet("color: red; font-size: 9px")
        self.lbl_rfc_error.setGeometry(QRect(110, 50, 200, 16))
        self.lbl_rfc_error.hide()

        # ── Nombre ───────────────────────────────────────────
        self.lbl_nombre = QLabel("Nombre", self.centralwidget)
        self.lbl_nombre.setGeometry(QRect(10, 75, 91, 25))

        self.txt_nombre = QLineEdit(self.centralwidget)
        self.txt_nombre.setGeometry(QRect(110, 75, 291, 28))

        # ── Régimen Fiscal ───────────────────────────────────
        self.lbl_regimen = QLabel("Régimen", self.centralwidget)
        self.lbl_regimen.setGeometry(QRect(10, 115, 91, 25))

        self.cmb_regimen = QComboBox(self.centralwidget)
        self.cmb_regimen.setGeometry(QRect(110, 115, 291, 28))
        for codigo, descripcion in REGIMENES_FISCALES:
            self.cmb_regimen.addItem(descripcion, userData=codigo)

        # ── Certificado (.cer) ───────────────────────────────
        self.lbl_cer = QLabel("Ruta CER", self.centralwidget)
        self.lbl_cer.setGeometry(QRect(10, 155, 91, 25))

        self.txt_cer = QLineEdit(self.centralwidget)
        self.txt_cer.setGeometry(QRect(110, 155, 251, 28))
        self.txt_cer.setEnabled(False)

        self.btn_cer = QToolButton(self.centralwidget)
        self.btn_cer.setText("...")
        self.btn_cer.setGeometry(QRect(368, 155, 32, 28))
        self.btn_cer.clicked.connect(self.seleccionar_cer)

        # ── Llave privada (.key) ─────────────────────────────
        self.lbl_key = QLabel("Ruta KEY", self.centralwidget)
        self.lbl_key.setGeometry(QRect(10, 195, 91, 25))

        self.txt_key = QLineEdit(self.centralwidget)
        self.txt_key.setGeometry(QRect(110, 195, 251, 28))
        self.txt_key.setEnabled(False)

        self.btn_key = QToolButton(self.centralwidget)
        self.btn_key.setText("...")
        self.btn_key.setGeometry(QRect(368, 195, 32, 28))
        self.btn_key.clicked.connect(self.seleccionar_key)

        # ── Contraseña ───────────────────────────────────────
        self.lbl_pass = QLabel("Contraseña", self.centralwidget)
        self.lbl_pass.setGeometry(QRect(10, 235, 91, 25))

        self.txt_pass = PasswordEdit(self.centralwidget)
        self.txt_pass.setGeometry(QRect(110, 235, 291, 28))

        # ── Botones OK / Cancelar ────────────────────────────
        self.buttonBox = QDialogButtonBox(self.centralwidget)
        self.buttonBox.setGeometry(QRect(130, 295, 261, 32))
        self.buttonBox.setStandardButtons(
            QDialogButtonBox.StandardButton.Cancel |
            QDialogButtonBox.StandardButton.Ok
        )
        self.buttonBox.rejected.connect(self._cancelar)
        self.buttonBox.accepted.connect(self.guardar_contribuyente)
        self.buttonBox.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)

        # ── Status bar ───────────────────────────────────────
        self.statusbar = QStatusBar(self)
        self.setStatusBar(self.statusbar)

        self.setCentralWidget(self.centralwidget)

        # Tab order
        QWidget.setTabOrder(self.txt_rfc, self.txt_nombre)
        QWidget.setTabOrder(self.txt_nombre, self.cmb_regimen)
        QWidget.setTabOrder(self.cmb_regimen, self.btn_cer)
        QWidget.setTabOrder(self.btn_cer, self.btn_key)
        QWidget.setTabOrder(self.btn_key, self.txt_pass)

    # ── Validación RFC ────────────────────────────────────────────────────────

    def valida_rfc(self):
        """Valida el RFC capturado en tiempo real al editar txt_rfc.

        Construye un objeto RFC para verificar el formato. Si es válido habilita
        el botón OK y llama a _verificar_rfc_existente; si no, lo deshabilita y
        muestra lbl_rfc_error.
        """
        rfc_texto = self.txt_rfc.text().strip().upper()
        try:
            self.rfc_objeto = RFC(rfc_texto)
            self.lbl_rfc_error.hide()
            self.buttonBox.button(QDialogButtonBox.StandardButton.Ok).setEnabled(True)
            self._verificar_rfc_existente()
        except ValueError:
            self.lbl_rfc_error.show()
            self.buttonBox.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)

    def _verificar_rfc_existente(self):
        """Consulta la DB para saber si el RFC ya está registrado.

        Si existe pregunta al usuario si desea editarlo: en caso afirmativo
        carga los datos y cambia self.modo a 'editar'; en caso negativo limpia
        los campos y deshabilita el botón OK.
        """
        resultado = self.db.consultar(
            "SELECT * FROM rfcs WHERE rfc = ?",
            (str(self.rfc_objeto),)
        )
        if not resultado:
            self.modo = "nuevo"
            return

        respuesta = QMessageBox.question(
            self, "RFC existente",
            "Este contribuyente ya existe.\n¿Deseas editarlo?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if respuesta == QMessageBox.StandardButton.Yes:
            self._cargar_datos(resultado[0])
            self.modo = "editar"
            self.txt_rfc.setEnabled(False)
        else:
            self._limpiar_campos_excepto_rfc()
            self.buttonBox.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)

    def _cargar_datos(self, fila):
        """Llena el formulario con los datos de un contribuyente existente.

        Args:
            fila: Tupla (rfc, nombre, regimen, ruta_cer, ruta_key, ruta_pass)
                  obtenida de la tabla rfcs.
        """
        _, nombre, regimen, ruta_cer, ruta_key, ruta_pass = fila

        self.txt_nombre.setText(nombre or "")

        if regimen is not None:
            idx = self.cmb_regimen.findData(str(regimen))
            if idx >= 0:
                self.cmb_regimen.setCurrentIndex(idx)

        self.cer_file_path = ruta_cer
        self.txt_cer.setText(ruta_cer or "")

        self.key_file_path = ruta_key
        self.txt_key.setText(ruta_key or "")

        self.txt_pass.setText(ruta_pass or "")

    # ── Selección de archivos ─────────────────────────────────────────────────

    def seleccionar_cer(self):
        """Abre diálogo para seleccionar el archivo .cer del certificado FIEL."""
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar certificado", "", "Certificado (*.cer)"
        )
        if ruta:
            self.cer_file_path = ruta
            self.txt_cer.setText(ruta)

    def seleccionar_key(self):
        """Abre diálogo para seleccionar el archivo .key de la llave privada FIEL."""
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar llave privada", "", "Archivo Key (*.key)"
        )
        if ruta:
            self.key_file_path = ruta
            self.txt_key.setText(ruta)

    # ── Guardar (alta o actualización) ───────────────────────────────────────

    def guardar_contribuyente(self):
        """Valida campos obligatorios y delega a _insertar o _actualizar según self.modo."""
        rfc = str(self.rfc_objeto)
        nombre = self.txt_nombre.text().strip()
        regimen = self.cmb_regimen.currentData()
        contrasenia = self.txt_pass.text()

        if not nombre:
            QMessageBox.warning(self, "Datos incompletos", "El nombre es obligatorio.")
            return
        if not self.cer_file_path:
            QMessageBox.warning(self, "Datos incompletos", "Selecciona el archivo CER.")
            return
        if not self.key_file_path:
            QMessageBox.warning(self, "Datos incompletos", "Selecciona el archivo KEY.")
            return

        if self.modo == "nuevo":
            self._insertar(rfc, nombre, regimen, contrasenia)
        else:
            self._actualizar(rfc, nombre, regimen, contrasenia)

    def _insertar(self, rfc, nombre, regimen, contrasenia):
        """Inserta el contribuyente en la DB y crea su carpeta de descarga.

        Crea ./cfdis/{rfc}/ para almacenar los ZIPs futuros. Emite
        contribuyente_guardado al terminar.

        Args:
            rfc: RFC validado como cadena.
            nombre: Nombre o razón social del contribuyente.
            regimen: Código de régimen fiscal seleccionado.
            contrasenia: Contraseña de la llave privada FIEL.
        """
        try:
            self.db.ejecutar(
                """INSERT INTO rfcs (rfc, nombre, regimen, ruta_cer, ruta_key, ruta_pass)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (rfc, nombre, regimen, self.cer_file_path, self.key_file_path, contrasenia)
            )
            os.makedirs(os.path.join(DIRECTORIO_CFDIS, rfc), exist_ok=True)
            QMessageBox.information(self, "Éxito", "Contribuyente dado de alta correctamente.")
            self.contribuyente_guardado.emit(rfc)
            self.limpiar()
            self.close()
        except IntegrityError:
            QMessageBox.warning(self, "Error", "El RFC ya existe en la base de datos.")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo guardar: {e}")

    def _actualizar(self, rfc, nombre, regimen, contrasenia):
        """Actualiza los datos del contribuyente en la DB.

        No recrea la carpeta si ya existe. Emite contribuyente_guardado al terminar.

        Args:
            rfc: RFC del contribuyente a actualizar.
            nombre: Nombre o razón social actualizado.
            regimen: Código de régimen fiscal actualizado.
            contrasenia: Contraseña de la llave privada actualizada.
        """
        try:
            self.db.ejecutar(
                """UPDATE rfcs
                   SET nombre = ?, regimen = ?, ruta_cer = ?, ruta_key = ?, ruta_pass = ?
                   WHERE rfc = ?""",
                (nombre, regimen, self.cer_file_path, self.key_file_path, contrasenia, rfc)
            )
            os.makedirs(os.path.join(DIRECTORIO_CFDIS, rfc), exist_ok=True)
            QMessageBox.information(self, "Éxito", "Contribuyente actualizado correctamente.")
            self.contribuyente_guardado.emit(rfc)
            self.limpiar()
            self.close()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo actualizar: {e}")

    # ── Utilidades ────────────────────────────────────────────────────────────

    def _cancelar(self):
        """Cierra el formulario descartando cambios."""
        self.limpiar()
        self.close()

    def limpiar(self):
        """Resetea todos los campos del formulario al estado inicial."""
        self.txt_rfc.clear()
        self.txt_rfc.setEnabled(True)
        self._limpiar_campos_excepto_rfc()
        self.lbl_rfc_error.hide()
        self.buttonBox.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
        self.modo = "nuevo"

    def _limpiar_campos_excepto_rfc(self):
        """Limpia nombre, régimen, archivos y contraseña sin tocar el campo RFC."""
        self.txt_nombre.clear()
        self.cmb_regimen.setCurrentIndex(0)
        self.txt_cer.clear()
        self.txt_key.clear()
        self.txt_pass.clear()
        self.cer_file_path = None
        self.key_file_path = None


# ── Widget de contraseña con toggle ──────────────────────────────────────────

class PasswordEdit(QLineEdit):
    """QLineEdit con botón de ojo para mostrar/ocultar la contraseña.

    Muestra el texto enmascarado por defecto. El ícono de candado en el
    extremo derecho permite alternar la visibilidad.
    """

    CSS = """QLineEdit { height: 28px; }"""

    def __init__(self, parent):
        """Configura el modo contraseña y agrega el botón de toggle.

        Args:
            parent: Widget padre de PySide6.
        """
        super().__init__(parent)
        self.setStyleSheet(self.CSS)
        self.setEchoMode(QLineEdit.EchoMode.Password)

        self.visible_icon = QIcon(resource_path("assets/lock-open.svg"))
        self.hidden_icon = QIcon(resource_path("assets/lock-off.svg"))

        self.toggle_action = self.addAction(self.hidden_icon, QLineEdit.ActionPosition.TrailingPosition)
        self.toggle_action.triggered.connect(self._toggle_visibilidad)
        self._mostrar = False

    def _toggle_visibilidad(self):
        """Alterna entre mostrar el texto en claro y enmascarado."""
        if self._mostrar:
            self.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_action.setIcon(self.hidden_icon)
        else:
            self.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_action.setIcon(self.visible_icon)
        self._mostrar = not self._mostrar
