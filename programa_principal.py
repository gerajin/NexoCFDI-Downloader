import os
from datetime import datetime

from satcfdi.models import Signer
from satcfdi.pacs.sat import TipoDescargaMasivaTerceros, EstadoSolicitud, EstadoComprobante, CodigoEstadoSolicitud

from PySide6.QtWidgets import (
     QMainWindow, QPushButton, 
    QLabel, QWidget,
    QComboBox, QCalendarWidget,
    QTableWidget, QFrame, QRadioButton, QStatusBar,
    QMessageBox, QTableWidgetItem, QTabWidget, QAbstractItemView
    )
from sat_service import SolicitudParams, SATService

from PySide6.QtCore import QSize, QRect, QDate, Qt
from PySide6.QtGui import QPixmap

from alta_rfc import AltaRFC
from db import resource_path

STYLESHEET = """
/* ── Paleta
   frozen-water : #bee9e8
   pacific-blue : #62b6cb
   yale-blue    : #1b4965
   pale-sky     : #cae9ff
   fresh-sky    : #5fa8d3
   bg           : #f0f8fc  (pale-sky + blanco — contraste claro)
   surface      : #ffffff
   text         : #1b4965  (yale)
   text-muted   : #4a7c96
──────────────────────────────── */

QMainWindow {
    background-color: #f0f8fc;
}
QWidget#centralwidget {
    background-color: #f0f8fc;
}

QLabel, QPushButton, QLineEdit, QComboBox, QRadioButton,
QTableWidget, QHeaderView, QTabBar, QStatusBar, QToolButton {
    font-family: Segoe UI;
    font-size: 12px;
    color: #1b4965;
}
QLabel {
    background: transparent;
    border: none;
}

/* ── Frames de filtros ── */
QFrame#filtros_estado, QFrame#filtros_tipo {
    background-color: #ffffff;
    border: 1px solid #bee9e8;
    border-radius: 8px;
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
    padding: 4px 10px;
    color: #1b4965;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #bee9e8;
    border-color: #5fa8d3;
}
QPushButton:pressed {
    background-color: #5fa8d3;
    color: #ffffff;
    border-color: #62b6cb;
}
QPushButton:disabled {
    background-color: #eaf5f8;
    color: #7aafca;
    border-color: #bee9e8;
}

/* ── Botones primarios (CTA) ── */
QPushButton#btn_hacer_solicitud,
QPushButton#btn_inicia_sesion {
    background-color: #1b4965;
    color: #ffffff;
    border: none;
    font-weight: 600;
}
QPushButton#btn_hacer_solicitud:hover,
QPushButton#btn_inicia_sesion:hover  { background-color: #163d55; }
QPushButton#btn_hacer_solicitud:pressed,
QPushButton#btn_inicia_sesion:pressed { background-color: #0f2d3f; }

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

/* ── Tabla ── */
QTableWidget {
    background-color: #ffffff;
    border: 1px solid #bee9e8;
    gridline-color: #eaf5f8;
    alternate-background-color: #f5fbfd;
    color: #1b4965;
}
QTableWidget::item {
    padding: 3px 6px;
}
QTableWidget::item:selected {
    background-color: #cae9ff;
    color: #1b4965;
}
QHeaderView::section {
    background-color: #1b4965;
    color: #cae9ff;
    font-weight: 600;
    font-size: 11px;
    padding: 5px 8px;
    border: none;
    border-right: 1px solid #163d55;
}

/* ── Tabs ── */
QTabWidget::pane {
    border: 1px solid #bee9e8;
    background: #ffffff;
}
QTabBar::tab {
    background: #cae9ff;
    color: #1b4965;
    padding: 5px 16px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    margin-right: 2px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #1b4965;
    color: #cae9ff;
    font-weight: 600;
}
QTabBar::tab:hover:!selected {
    background: #bee9e8;
    color: #1b4965;
}

/* ── Radio ── */
QRadioButton {
    spacing: 6px;
    background: transparent;
    border: none;
    color: #1b4965;
}
QRadioButton::indicator {
    width: 13px;
    height: 13px;
    border-radius: 7px;
    border: 1px solid #62b6cb;
    background: #ffffff;
}
QRadioButton::indicator:checked {
    background: #5fa8d3;
    border-color: #5fa8d3;
}

/* ── Calendario ── */
QCalendarWidget {
    border: 1px solid #62b6cb;
    border-radius: 8px;
    background-color: #ffffff;
}
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #cae9ff;
    border-radius: 7px 7px 0px 0px;
}
QCalendarWidget QToolButton {
    background: transparent;
    border: none;
    color: #1b4965;
    font-size: 12px;
    font-weight: 600;
    padding: 1px 3px;
}
QCalendarWidget QToolButton#qt_calendar_monthbutton {
    min-width: 88px;
}
QCalendarWidget QToolButton:hover {
    background-color: #bee9e8;
    border-radius: 4px;
}
QCalendarWidget QSpinBox {
    color: #1b4965;
    background: transparent;
    border: none;
    font-weight: 600;
    min-width: 46px;
}
QCalendarWidget QAbstractItemView {
    background: #ffffff;
    selection-background-color: #5fa8d3;
    selection-color: #ffffff;
    gridline-color: #eaf5f8;
    color: #1b4965;
}
QCalendarWidget QAbstractItemView:disabled {
    color: #bee9e8;
}

/* ── Indicador de sesión ── */
QLabel#indicador_sesion {
    border-radius: 10px;
    background: qradialgradient(
        cx: 0.35, cy: 0.35, radius: 0.8,
        stop: 0 #bee9e8,
        stop: 1 #62b6cb
    );
}

/* ── Status bar ── */
QStatusBar {
    background-color: #e0f3f8;
    color: #4a7c96;
    font-size: 11px;
    border-top: 1px solid #bee9e8;
}

/* ── Scrollbars ── */
QScrollBar:vertical {
    background: #eaf5f8;
    width: 7px;
    border-radius: 3px;
    border: none;
}
QScrollBar::handle:vertical {
    background: #bee9e8;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #62b6cb; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar:horizontal {
    background: #eaf5f8;
    height: 7px;
    border-radius: 3px;
    border: none;
}
QScrollBar::handle:horizontal {
    background: #bee9e8;
    border-radius: 3px;
    min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #62b6cb; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }
"""

class ProgramaPrincipal(QMainWindow):
    """Ventana principal de la aplicación de Descarga Masiva de CFDIs.

    Gestiona el ciclo completo: autenticación con FIEL, envío de solicitudes
    al SAT (emitidos/recibidos), seguimiento asíncrono del estado y descarga
    de paquetes ZIP con los XMLs.

    Attributes:
        db: Instancia de Database para persistencia local (SQLite).
        sat_service: Instancia de SATService activa durante la sesión; None si
            no hay sesión iniciada.
        error_fecha: Flag que bloquea el envío de solicitudes cuando las fechas
            seleccionadas son inválidas.
        params: Último SolicitudParams construido antes de enviar al SAT.
        tipo_solicitud: 'emitidos' | 'recibidos', según la selección actual.
        id_solicitud: ID de la última solicitud enviada exitosamente.
    """

    def __init__(self, db):
        """Construye y configura todos los widgets de la ventana principal.

        Args:
            db: Instancia de Database ya conectada a data.db.
        """
        super().__init__()
        self.db=db

        self.rfcs_window = None
        self.sat_service = None
        self.error_fecha = False
        self.estado_comprobantes = None
        self.tipo_solicitud = None
        self.id_solicitud = None
        self.setFixedSize(QSize(621, 700))
        self.setWindowTitle("Descarga Masiva CFDI con FIEL")
        self.setStyleSheet(STYLESHEET)

        self.centralwidget = QWidget(self)
        
        self.cb_rfcs_disponibles = QComboBox(self.centralwidget)
        self.cb_rfcs_disponibles.setGeometry(QRect(20, 30, 241, 22))
        self.rfcs_disponibles_db()

        self.lbl_selecciona_contrib = QLabel(self.centralwidget)
        self.lbl_selecciona_contrib.setGeometry(QRect(20, 10, 181, 16))
        self.lbl_selecciona_contrib.setObjectName(u"lbl_selecciona_contrib")

        self.btn_inicia_sesion = QPushButton(self.centralwidget)
        self.btn_inicia_sesion.setObjectName(u"btn_inicia_sesion")
        self.btn_inicia_sesion.setGeometry(QRect(280, 29, 101, 24))
        self.btn_inicia_sesion.clicked.connect(self.manejo_sesion)
        
        self.cal_fecha_inicial = QCalendarWidget(self.centralwidget)
        self.cal_fecha_inicial.setObjectName(u"cal_fecha_inicial")
        self.cal_fecha_inicial.setSelectedDate(QDate.currentDate().addDays(-2))
        self.cal_fecha_inicial.setGeometry(QRect(20, 80, 280, 210))
        self.cal_fecha_inicial.clicked.connect(self.validacion_fechas)

        self.lbl_fecha_fin_error = QLabel("Las fechas deben ser anteriores a fecha actual", self.centralwidget)
        self.lbl_fecha_fin_error.setStyleSheet("color: red; font-size: 9px")
        
        self.lbl_fecha_fin_error.setGeometry(QRect(230, 62, 200, 16))
        self.lbl_fecha_fin_error.hide()


        self.cal_fecha_final = QCalendarWidget(self.centralwidget)
        self.cal_fecha_final.setObjectName(u"cal_fecha_final")
        self.cal_fecha_final.setGeometry(QRect(320, 80, 280, 210))
        self.cal_fecha_final.setSelectedDate(QDate.currentDate().addDays(-1))
        self.cal_fecha_final.clicked.connect(self.validacion_fechas)

        self.btn_hacer_solicitud = QPushButton(self.centralwidget)
        self.btn_hacer_solicitud.setObjectName(u"btn_hacer_solicitud")
        self.btn_hacer_solicitud.setGeometry(QRect(430, 313, 121, 41))
        self.btn_hacer_solicitud.clicked.connect(self.iniciar_solicitud_emitidos_recibidos)

        self.tab_solicitud_responses = QTabWidget(self.centralwidget)
        self.tab_solicitud_responses.setObjectName(u"tabs")
        self.tab_solicitud_responses.setGeometry(QRect(20, 382, 581, 201))
        
        self.tbl_solicitudes_pendientes = QTableWidget(self.tab_solicitud_responses)
        self.tbl_solicitudes_pendientes.setObjectName(u"tbl_solicitudes_pendientes")
        self.tbl_solicitudes_pendientes.setGeometry(QRect(20, 370, 581, 201))
        self.tbl_solicitudes_pendientes.setColumnCount(6)
        self.tbl_solicitudes_pendientes.setHorizontalHeaderLabels(["ID solicitud", "Fecha inicial","Fecha final", "Fecha creación", "Estatus", "Tipo de solicitud"])
        self.tbl_solicitudes_pendientes.cellDoubleClicked.connect(self.ver_respuesta)

        self.tbl_respuestas = QTableWidget(self.tab_solicitud_responses)
        self.tbl_respuestas.setObjectName(u"tbl_respuestas")
        self.tbl_respuestas.setGeometry(QRect(20, 370, 581, 201))
        self.tbl_respuestas.setColumnCount(4)
        self.tbl_respuestas.setHorizontalHeaderLabels(["ID solicitud", "ID Paquete", "NumeroCFDIs", "Descargar"])
        
        self.tab_solicitud_responses.addTab(self.tbl_solicitudes_pendientes, "Solicitudes")
        self.tab_solicitud_responses.addTab(self.tbl_respuestas, "Respuestas")

        self.indicador_sesion = QLabel(self.centralwidget)
        self.indicador_sesion.setObjectName(u"indicador_sesion")
        self.indicador_sesion.setText("")
        self.indicador_sesion.setGeometry(QRect(390, 30, 21, 21))
        self.indicador_sesion.setStyleSheet("""  background-color: gray;
                                            border: none;
                                            border-radius: 10px;
                                            
                                            """)

        self.btn_nuevo_contribuyente = QPushButton(self.centralwidget)
        self.btn_nuevo_contribuyente.setObjectName(u"btn_nuevo_contribuyente")
        self.btn_nuevo_contribuyente.setGeometry(QRect(450, 20, 151, 41))
        self.btn_nuevo_contribuyente.clicked.connect(self.show_alta_rfc)
        
        self.filtros_estado = QFrame(self.centralwidget)
        self.filtros_estado.setObjectName(u"filtros_estado")
        self.filtros_estado.setGeometry(QRect(70, 293, 120, 81))
        self.filtros_estado.setFrameShape(QFrame.Shape.StyledPanel)
        self.filtros_estado.setFrameShadow(QFrame.Shadow.Raised)
        
        self.vigentes = QRadioButton(self.filtros_estado)
        self.vigentes.setObjectName(u"VIGENTE")
        self.vigentes.setGeometry(QRect(10, 10, 101, 25))
        self.vigentes.setChecked(True)
        
        self.todos = QRadioButton(self.filtros_estado)
        self.todos.setObjectName(u"TODOS")
        self.todos.setGeometry(QRect(10, 30, 101, 25))
        
        self.cancelados = QRadioButton(self.filtros_estado)
        self.cancelados.setObjectName(u"CANCELADO")
        self.cancelados.setGeometry(QRect(10, 50, 101, 25))
        
        
        self.filtros_tipo = QFrame(self.centralwidget)
        self.filtros_tipo.setObjectName(u"filtros_tipo")
        self.filtros_tipo.setGeometry(QRect(250, 293, 120, 80))
        
#        self.filtros_tipo.setSizePolicy(sizePolicy)
        self.filtros_tipo.setFrameShape(QFrame.Shape.StyledPanel)
        self.filtros_tipo.setFrameShadow(QFrame.Shadow.Raised)
        
        self.emitidos = QRadioButton(self.filtros_tipo)
        self.emitidos.setObjectName(u"emitidos")
        self.emitidos.setGeometry(QRect(10, 10, 96, 25))
        self.emitidos.setChecked(True)
        
        self.recibidos = QRadioButton(self.filtros_tipo)
        self.recibidos.setObjectName(u"recibidos")
        self.recibidos.setGeometry(QRect(10, 40, 96, 25))
        
        #Textos y configuraciones finales
        self.statusbar = QStatusBar(self)
        self.statusbar.setObjectName(u"statusbar")
        self.setStatusBar(self.statusbar)
        self.setWindowTitle(u"Descarga Masiva CFDI's")
        self.lbl_selecciona_contrib.setText(u"Selecciona un Contribuyente")
        self.btn_inicia_sesion.setText(u"Inicia sesi\u00f3n")
        self.btn_hacer_solicitud.setText(u"Hacer solicitud")
        self.btn_nuevo_contribuyente.setText(u"Nuevo Contribuyente")
        
        self.vigentes.setText(u"Vigentes")
        self.todos.setText(u"Todos")
        self.cancelados.setText(u"Cancelados")
        self.emitidos.setText(u"Emitidos")
        self.recibidos.setText(u"Recibidos")

        QWidget.setTabOrder(self.cb_rfcs_disponibles, self.btn_inicia_sesion)
        QWidget.setTabOrder(self.btn_inicia_sesion, self.cal_fecha_inicial)
        QWidget.setTabOrder(self.cal_fecha_inicial, self.cal_fecha_final)
        QWidget.setTabOrder(self.cal_fecha_final, self.vigentes)
        QWidget.setTabOrder(self.vigentes, self.todos)
        QWidget.setTabOrder(self.todos, self.cancelados)
        QWidget.setTabOrder(self.cancelados, self.emitidos)
        QWidget.setTabOrder(self.emitidos, self.recibidos)
        QWidget.setTabOrder(self.recibidos, self.btn_hacer_solicitud)
        QWidget.setTabOrder(self.btn_hacer_solicitud, self.tbl_solicitudes_pendientes)
        QWidget.setTabOrder(self.tbl_solicitudes_pendientes, self.btn_nuevo_contribuyente)

        # ── Branding Nexo ────────────────────────────────────
        self.lbl_logo_nexo = QLabel(self.centralwidget)
        self.lbl_logo_nexo.setGeometry(QRect(246, 593, 129, 60))
        _pixmap = QPixmap(resource_path("assets/nexo_logominimalist.jpg"))
        if not _pixmap.isNull():
            self.lbl_logo_nexo.setPixmap(
                _pixmap.scaled(129, 60, Qt.AspectRatioMode.KeepAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
            )
        self.lbl_logo_nexo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_nexo_link = QLabel(
            '<a href="https://nexocontable.com.mx" '
            'style="color:#5B4FE9;text-decoration:none;font-size:11px;font-weight:600;">'
            'nexocontable.com.mx</a>',
            self.centralwidget
        )
        self.lbl_nexo_link.setOpenExternalLinks(True)
        self.lbl_nexo_link.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_nexo_link.setGeometry(QRect(211, 655, 199, 20))

        self.setCentralWidget(self.centralwidget)
        
    def show_alta_rfc(self, checked):
        """Abre la ventana AltaRFC para registrar o editar un contribuyente.

        Reutiliza la instancia si ya existe. Conecta la señal
        contribuyente_guardado para refrescar el combobox al guardar.
        """
        if self.rfcs_window is None:
            self.rfcs_window = AltaRFC(self.db)
        self.rfcs_window.show()
        self.rfcs_window.contribuyente_guardado.connect(self._actualizar_rfc_box)

    def rfcs_disponibles_db(self):
        """Carga en cb_rfcs_disponibles todos los RFCs registrados en la DB.

        Formato de cada ítem: 'RFC-Nombre'. Llamado al iniciar y tras guardar
        un nuevo contribuyente.
        """
        datos = self.db.consultar("SELECT rfc, nombre FROM rfcs")
        if datos:
            for rfc, nombre in datos:
                self.cb_rfcs_disponibles.addItem(f"{rfc}-{nombre}")
    
    def manejar_indicador_sesion(self, estado):
        """Cambia el color del indicador circular de sesión.

        Args:
            estado: 'ok' (verde), 'error' (rojo), 'pendiente' (amarillo).
                    Cualquier otro valor pone el indicador en gris.
        """
        colores ={
            "ok" : "#4CAF50",
            "error": "#F44336",
            "pendiente" : "#FFC107",
        }

        color = colores.get(estado,"gray")

        self.indicador_sesion.setStyleSheet(f"background-color: {color};border: none; border-radius: 10px;")
        
    def manejo_sesion(self):
        """Toggle de sesión: inicia si no hay sesión activa, cierra si la hay."""
        if not self.sat_service:
            self._iniciar_sesion()
            
        else:
            
            self._cerrar_sesion()

    def rfc_seleccionado(self, rfc):
        """Obtiene rutas de certificado y contraseña del RFC desde la DB.

        Args:
            rfc: Cadena RFC a buscar.

        Returns:
            Lista de tuplas [(ruta_cer, ruta_key, ruta_pass)].
        """
        return self.db.consultar("SELECT ruta_cer, ruta_key, ruta_pass from rfcs where rfc=?",(rfc,))

    def _iniciar_sesion(self):
        """Construye el Signer con los archivos FIEL guardados en DB y abre sesión.

        Valida que el RFC del certificado coincida con el RFC seleccionado en el
        combobox. Si es correcto instancia SATService, bloquea el combobox,
        actualiza el indicador a verde y carga el historial de solicitudes.

        Raises:
            ValueError: Contraseña incorrecta para la llave privada.
            KeyError: El RFC del certificado no coincide con el seleccionado.
        """

        contribuyente = self.cb_rfcs_disponibles.currentText().split("-")
        rfc = contribuyente[0]
        
        data = self.rfc_seleccionado(rfc)
        ruta_cer = data[0][0]
        ruta_key = data[0][1]
        password = data[0][2]
        try:
            signer = Signer.load(
                certificate=open(ruta_cer, 'rb').read(),
                key=open(ruta_key, 'rb').read(),
                password=password
            )
            
            if signer.rfc != rfc:
                raise KeyError("El certificado no corresponde con el Contribuyente")
            
            self.sat_service = SATService(
                signer=signer
            )


            self.btn_inicia_sesion.setText("Cerrar Sesión") #Si la autenticación es correcta cambiar el boton de inicio de sesión a cerrar sesión
            self.cb_rfcs_disponibles.setEnabled(False) # Una vez iniciada sesión no se puede seleccionar otro RFC
            self.manejar_indicador_sesion("ok") #variable para comunicar que la sesión esta iniciada
            self.mostrar_solicitudes(rfc) # llama a la función que extrae las solicitudes pendientes del rfc seleccionado.
            return self.sat_service
        
        except ValueError:
            QMessageBox.warning(self, "Error", "Contraseña incorrecta")
            self.manejar_indicador_sesion("error")
            
        except KeyError:
            QMessageBox.warning(self, "Error", "El certificado no corresponde con el Contribuyente")
            self.manejar_indicador_sesion("error")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"{e}")
            self.manejar_indicador_sesion("error")
        
    def _cerrar_sesion(self):
        """Destruye sat_service y restaura la UI al estado sin sesión."""
        self.sat_service = None
        self.btn_inicia_sesion.setText("Iniciar Sesión")
        self.manejar_indicador_sesion("pendiente")
        self.cb_rfcs_disponibles.setEnabled(True)

    def _actualizar_rfc_box(self, rfc):
        """Slot conectado a AltaRFC.contribuyente_guardado. Recarga el combobox.

        Args:
            rfc: RFC recién guardado (no se usa directamente; se recarga todo).
        """
        self.cb_rfcs_disponibles.clear()
        self.rfcs_disponibles_db()

    def validacion_fechas(self, date):
        """Valida que ambas fechas seleccionadas sean anteriores a hoy.

        Conectado al signal clicked de ambos calendarios. Muestra u oculta
        lbl_fecha_fin_error y actualiza self.error_fecha para bloquear el envío.

        Args:
            date: Fecha clickeada (QDate, no se usa directamente).
        """

        if self.cal_fecha_inicial.selectedDate() >= QDate.currentDate() or self.cal_fecha_final.selectedDate() >= QDate.currentDate():
            self.lbl_fecha_fin_error.show()
            self.error_fecha = True
        else:
            self.lbl_fecha_fin_error.hide()
            self.error_fecha = False
               
    def iniciar_solicitud_emitidos_recibidos(self):
        """Construye SolicitudParams y delega a solicitar_emitidos o solicitar_recibidos.

        Valida que haya sesión activa y que las fechas sean correctas antes de
        proceder. Lee el estado del comprobante (Vigente/Cancelado/Todos) y el
        tipo (emitidos/recibidos) de los radio buttons correspondientes.
        """

        if self.sat_service == None:
            QMessageBox.warning(self, "Error","Necesita iniciar sesión primero")
            return None

        if self.error_fecha ==True:
            QMessageBox.warning(self, "Error","Fecha no puede ser mayor a la actual")
            return None


        for estado in self.filtros_estado.findChildren(QRadioButton):
            if estado.isChecked():
                print(estado.objectName())
                self.estado_comprobantes = EstadoComprobante[estado.objectName()]
        
        self.params = SolicitudParams(
            fecha_inicial = self.cal_fecha_inicial.selectedDate().toPython(),
            fecha_final = self.cal_fecha_final.selectedDate().toPython(),
            rfc_ordenante = self.sat_service.rfc,
            tipo_solicitud = TipoDescargaMasivaTerceros.CFDI,
            estado_comprobante = self.estado_comprobantes)
        
        
        
        for rb in self.filtros_tipo.findChildren(QRadioButton):
            if rb.isChecked():
                print(rb.objectName())
                if rb.objectName() == "emitidos":
                    self.tipo_solicitud = rb.objectName()
                    self.solicitar_emitidos()
                if rb.objectName() == "recibidos":
                    self.tipo_solicitud = rb.objectName()
                    self.solicitar_recibidos()
        
    def solicitar_emitidos(self):
        """Envía solicitud de CFDIs emitidos al SAT y persiste el resultado."""
        response = self.sat_service.solicitud_emitidas(self.params)
        self.guardar_solicitud(response=response)
        self.mostrar_solicitudes()

    def solicitar_recibidos(self):
        """Envía solicitud de CFDIs recibidos al SAT y persiste el resultado."""
        response = self.sat_service.solicitud_recibidas(self.params)
        self.guardar_solicitud(response=response)
        self.mostrar_solicitudes()

    def guardar_solicitud(self, response):
        """Persiste una solicitud aceptada por el SAT en la tabla solicitudes.

        Si el SAT devuelve IdSolicitud guarda el registro y muestra confirmación.
        Si no (error), lanza LookupError con el código y mensaje del SAT.

        Args:
            response: dict devuelto por solicitar_emitidos / solicitar_recibidos.

        Raises:
            LookupError: Cuando el SAT rechaza la solicitud (sin IdSolicitud).
        """
        self.id_solicitud = response.get('IdSolicitud')
        cod_status = response.get('CodEstatus')
        mensaje = response.get('Mensaje')

        if self.id_solicitud:
            self.db.ejecutar("""INSERT INTO solicitudes 
                    (solicitante, fecha_inicial, fecha_final, tipo_solicitud, estado_comprobante, id_solicitud, cod_estatus, mensaje)
                    VALUES (?,?,?,?,?,?,?,?)""", 
                    (self.params.rfc_ordenante,
                    self.params.fecha_inicial,
                    self.params.fecha_final,
                    self.tipo_solicitud,
                    self.params.estado_comprobante,
                    self.id_solicitud,
                    cod_status,
                    mensaje,
                    ))
            QMessageBox.information(self, "Exito",f"Codigo{cod_status}: {mensaje}\n {self.id_solicitud}")
        else:
            QMessageBox.warning(self, "Error",f"Error {cod_status}: {mensaje}")
            raise LookupError(f"Error {cod_status}: {mensaje}" )

    def mostrar_solicitudes(self, rfc=None):
        """Recarga tbl_solicitudes_pendientes con el historial del RFC activo.

        Args:
            rfc: RFC a consultar. Si es None usa self.sat_service.rfc.
        """
        if rfc is None:
            rfc = str(self.sat_service.rfc)
        self.tbl_solicitudes_pendientes.clearContents()
        solicitudes = self.db.consultar("SELECT id_solicitud, fecha_inicial,fecha_final, fecha_creacion, cod_estatus, tipo_solicitud FROM solicitudes WHERE solicitante = ? ORDER BY fecha_creacion DESC", (rfc,))
        self.tbl_solicitudes_pendientes.setRowCount(len(solicitudes))
        for i, data in enumerate(solicitudes):
            for j in range(len(data)):
                self.tbl_solicitudes_pendientes.setItem(i,j,QTableWidgetItem(str(data[j]) if data[j] is not None else ""))
        self.tbl_solicitudes_pendientes.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            
    # Estados finales: ya no tiene caso volver a consultar el SAT
    _ESTADOS_FINALES = {EstadoSolicitud.TERMINADA, EstadoSolicitud.RECHAZADA,
                        EstadoSolicitud.ERROR, EstadoSolicitud.VENCIDA}

    # Límites de descarga de paquetes definidos por el SAT
    MAX_DESCARGAS_PAQUETE = 2
    HORAS_EXPIRACION_PAQUETE = 72

    _MENSAJES_CODIGO = {
        CodigoEstadoSolicitud.EXITO:              None,  # sin alerta, flujo normal
        CodigoEstadoSolicitud.AGOTADO:            "Se agotó el límite de solicitudes para estos parámetros.",
        CodigoEstadoSolicitud.TOPE_MAXIMO:        "Rango de fechas muy amplio. Reduzca el período de consulta.",
        CodigoEstadoSolicitud.NO_ENCONTRADO:      "No se encontró información para el período solicitado.",
        CodigoEstadoSolicitud.DUPLICADO:          "Ya existe una solicitud vigente con los mismos parámetros.",
        CodigoEstadoSolicitud.ERROR_NO_CONTROLADO:"Error no controlado en el SAT. Intente más tarde.",
    }

    def ver_respuesta(self, row):
        """Verifica el estado de la solicitud seleccionada.
        Si ya está en estado final recupera de DB sin consultar el SAT."""
        self.tab_solicitud_responses.setCurrentIndex(1)
        self.id_sol_respuesta = self.tbl_solicitudes_pendientes.item(row, 0).text()

        # Revisar si ya tenemos respuesta final en DB
        existente = self.db.consultar(
            "SELECT estado, codigo_estado_solicitud FROM respuestas WHERE id_solicitud = ?",
            (self.id_sol_respuesta,)
        )
        if existente:
            estado_db, codigo_db = existente[0]
            if EstadoSolicitud(estado_db) in self._ESTADOS_FINALES:
                # Estado final — no volver a consultar SAT
                estado_nombre = EstadoSolicitud(estado_db).name
                self.statusbar.showMessage(f"Solicitud {self.id_sol_respuesta[:8]}… — estado final ({estado_nombre}), cargado de DB")
                paquetes = self.db.consultar(
                    "SELECT id_paquete FROM paquetes WHERE id_solicitud = ?",
                    (self.id_sol_respuesta,)
                )
                self._mostrar_desde_db(self.id_sol_respuesta, estado_db, codigo_db, paquetes)
                self._alertar_codigo_estado(codigo_db)
                return

        # Estado pendiente o sin registro — consultar SAT
        self.statusbar.showMessage(f"Consultando SAT para {self.id_sol_respuesta[:8]}…")
        try:
            response = self.sat_service.verificar_solicitud(self.id_sol_respuesta)
            estado_nombre = EstadoSolicitud(response['EstadoSolicitud']).name
            self.statusbar.showMessage(f"SAT respondió: {estado_nombre} — {response.get('Mensaje','')}")
            self.actualizar_respuesta_solicitud(self.id_sol_respuesta, response)
            self._mostrar_solicitudes_en_tabla(self.id_sol_respuesta, response)
            self._alertar_codigo_estado(response.get('CodigoEstadoSolicitud'))
        except Exception as e:
            self.statusbar.showMessage(f"Error al consultar SAT: {e}")
            QMessageBox.warning(self, "Error", f"No se pudo verificar la solicitud: {e}")

    def _alertar_codigo_estado(self, codigo):
        """Muestra QMessageBox.warning si CodigoEstadoSolicitud indica un problema.

        No muestra nada para el código 5000 (éxito) ni cuando codigo es None.

        Args:
            codigo: Valor de CodigoEstadoSolicitud recibido del SAT (str o None).
        """
        if not codigo:
            return
        try:
            clave = CodigoEstadoSolicitud(codigo)
        except ValueError:
            QMessageBox.warning(self, "Aviso SAT", f"Código desconocido: {codigo}")
            return
        mensaje = self._MENSAJES_CODIGO.get(clave)
        if mensaje:
            QMessageBox.warning(self, "Aviso SAT", mensaje)

    def _boton_descarga(self, id_solicitud, id_paquete):
        """Crea un QPushButton de descarga, deshabilitado si el paquete no está disponible.

        Args:
            id_solicitud: UUID de la solicitud.
            id_paquete: Identificador del paquete.

        Returns:
            QPushButton configurado con estado y tooltip adecuados.
        """
        descargable, motivo = self._estado_paquete(id_paquete)
        btn = QPushButton("Descargar")
        if descargable:
            btn.clicked.connect(
                lambda checked, sol=id_solicitud, paq=id_paquete: self.descargar_solicitud(sol, paq)
            )
        else:
            btn.setEnabled(False)
            btn.setToolTip(motivo)
        return btn

    def _mostrar_desde_db(self, id_solicitud, estado, codigo_estado, paquetes):
        """Llena tbl_respuestas con datos guardados en DB (sin llamar al SAT).

        Usado cuando la solicitud ya está en estado final. Si hay paquetes
        registrados muestra un botón Descargar por fila (deshabilitado si se
        agotaron las descargas o venció el paquete); si no hay paquetes, muestra
        el mensaje de CodigoEstadoSolicitud correspondiente.

        Args:
            id_solicitud: UUID de la solicitud.
            estado: Valor entero de EstadoSolicitud almacenado en DB.
            codigo_estado: Valor str de CodigoEstadoSolicitud almacenado en DB.
            paquetes: Lista de tuplas [(id_paquete,)] de la tabla paquetes.
        """
        ids_paquetes = [p[0] for p in paquetes]
        estado_texto = self.manejo_icono_estatus_solicitud(EstadoSolicitud(estado))
        self.tbl_respuestas.clearContents()
        if ids_paquetes:
            self.tbl_respuestas.setRowCount(len(ids_paquetes))
            for i, id_paquete in enumerate(ids_paquetes):
                self.tbl_respuestas.setItem(i, 0, QTableWidgetItem(id_solicitud))
                self.tbl_respuestas.setItem(i, 1, QTableWidgetItem(id_paquete))
                self.tbl_respuestas.setItem(i, 2, QTableWidgetItem(""))
                self.tbl_respuestas.setCellWidget(i, 3, self._boton_descarga(id_solicitud, id_paquete))
        else:
            codigo_texto = self._MENSAJES_CODIGO.get(
                CodigoEstadoSolicitud(codigo_estado) if codigo_estado else None, estado_texto
            ) or estado_texto
            self.tbl_respuestas.setRowCount(1)
            self.tbl_respuestas.setItem(0, 0, QTableWidgetItem(id_solicitud))
            self.tbl_respuestas.setItem(0, 1, QTableWidgetItem("—"))
            self.tbl_respuestas.setItem(0, 2, QTableWidgetItem("0"))
            self.tbl_respuestas.setItem(0, 3, QTableWidgetItem(codigo_texto))
        self.tbl_respuestas.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

    def actualizar_respuesta_solicitud(self, id_solicitud, response):
        """Persiste la respuesta de verificar_solicitud en las tablas respuestas y paquetes.

        Hace upsert en respuestas (INSERT OR REPLACE) para que siempre refleje
        el estado más reciente. Inserta cada IdPaquete en paquetes solo si no
        existe (INSERT OR IGNORE). Actualiza cod_estatus en solicitudes.

        Args:
            id_solicitud: UUID de la solicitud verificada.
            response: dict devuelto por SATService.verificar_solicitud.
        """
        cod_status = response.get('CodEstatus')
        codigo_estado_solicitud = response.get('CodigoEstadoSolicitud')
        mensaje = response.get('Mensaje')
        estado = response.get('EstadoSolicitud')
        numero_cfdis = response.get('NumeroCFDIs', 0)
        ids_paquetes = response.get('IdsPaquetes') or []

        self.db.ejecutar(
            """INSERT OR REPLACE INTO respuestas
               (id_solicitud, rfc_solicitante, cod_status, codigo_estado_solicitud, mensaje, estado, numero_cfdis)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (id_solicitud, str(self.sat_service.rfc), cod_status, codigo_estado_solicitud, mensaje, estado, numero_cfdis)
        )
        for id_paquete in ids_paquetes:
            self.db.ejecutar(
                """INSERT OR IGNORE INTO paquetes (id_solicitud, id_paquete, cant_descargas)
                   VALUES (?, ?, 0)""",
                (id_solicitud, id_paquete)
            )
        self.db.ejecutar(
            "UPDATE solicitudes SET cod_estatus = ? WHERE id_solicitud = ?",
            (cod_status, id_solicitud)
        )

    def _mostrar_solicitudes_en_tabla(self, id_solicitud, response):
        """Puebla tbl_respuestas con la respuesta fresca del SAT.

        Si la respuesta incluye IdsPaquetes muestra una fila por paquete con
        botón Descargar. Si no, muestra una fila de estado con el texto
        descriptivo del EstadoSolicitud actual.

        Args:
            id_solicitud: UUID de la solicitud verificada.
            response: dict devuelto por SATService.verificar_solicitud.
        """
        ids_paquetes = response.get('IdsPaquetes') or []
        numero_cfdis = response.get('NumeroCFDIs', 0)
        estado = response.get('EstadoSolicitud')
        estado_texto = self.manejo_icono_estatus_solicitud(estado)

        self.tbl_respuestas.clearContents()

        if ids_paquetes:
            self.tbl_respuestas.setRowCount(len(ids_paquetes))
            for i, id_paquete in enumerate(ids_paquetes):
                self.tbl_respuestas.setItem(i, 0, QTableWidgetItem(id_solicitud))
                self.tbl_respuestas.setItem(i, 1, QTableWidgetItem(id_paquete))
                self.tbl_respuestas.setItem(i, 2, QTableWidgetItem(str(numero_cfdis)))
                self.tbl_respuestas.setCellWidget(i, 3, self._boton_descarga(id_solicitud, id_paquete))
        else:
            self.tbl_respuestas.setRowCount(1)
            self.tbl_respuestas.setItem(0, 0, QTableWidgetItem(id_solicitud))
            self.tbl_respuestas.setItem(0, 1, QTableWidgetItem("—"))
            self.tbl_respuestas.setItem(0, 2, QTableWidgetItem(str(numero_cfdis)))
            self.tbl_respuestas.setItem(0, 3, QTableWidgetItem(estado_texto))

        self.tbl_respuestas.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

    def _estado_paquete(self, id_paquete):
        """Determina si un paquete puede descargarse según límites del SAT.

        El SAT permite un máximo de 2 descargas por paquete y los invalida
        tras HORAS_EXPIRACION_PAQUETE horas. La antigüedad se mide desde
        respuestas.fecha_creacion (momento en que el SAT reportó TERMINADA).

        Args:
            id_paquete: Identificador del paquete a evaluar.

        Returns:
            Tupla (descargable: bool, motivo: str | None).
            motivo es None cuando descargable es True.
        """
        # fecha_creacion viene de respuestas (aproximación del momento en que el SAT terminó)
        fila = self.db.consultar(
            """SELECT p.cant_descargas, r.fecha_creacion
               FROM paquetes p
               JOIN respuestas r ON p.id_solicitud = r.id_solicitud
               WHERE p.id_paquete = ?""",
            (id_paquete,)
        )
        if not fila:
            return True, None
        cant, fecha_str = fila[0]
        if cant >= self.MAX_DESCARGAS_PAQUETE:
            return False, f"Límite de descargas alcanzado (máx. {self.MAX_DESCARGAS_PAQUETE})"
        if fecha_str:
            try:
                fecha = datetime.fromisoformat(str(fecha_str))
                edad_horas = (datetime.now() - fecha).total_seconds() / 3600
                if edad_horas > self.HORAS_EXPIRACION_PAQUETE:
                    return False, f"Paquete vencido (más de {self.HORAS_EXPIRACION_PAQUETE}h sin descargar)"
            except ValueError:
                pass
        return True, None

    def descargar_solicitud(self, id_solicitud, id_paquete):
        """Descarga el paquete ZIP del SAT y lo guarda en disco sin descomprimirlo.

        Guarda el ZIP en ./cfdis/{rfc}/. La descompresión queda a cargo del
        usuario. Valida los límites (cant_descargas y antigüedad) antes de
        proceder. Incrementa cant_descargas en la tabla paquetes.

        Args:
            id_solicitud: UUID de la solicitud a la que pertenece el paquete.
            id_paquete: Identificador del paquete a descargar.
        """
        descargable, motivo = self._estado_paquete(id_paquete)
        if not descargable:
            QMessageBox.warning(self, "No disponible", motivo)
            return

        rfc = str(self.sat_service.rfc)
        directorio = os.path.join("cfdis", rfc)
        os.makedirs(directorio, exist_ok=True)
        zip_path = os.path.join(directorio, f"{id_paquete}.zip")
        try:
            _, paquete = self.sat_service.descargar_paquete(id_paquete)
            with open(zip_path, "wb") as f:
                f.write(paquete)
            self.db.ejecutar(
                "UPDATE paquetes SET cant_descargas = cant_descargas + 1 WHERE id_paquete = ?",
                (id_paquete,)
            )
            QMessageBox.information(self, "Éxito", f"Paquete guardado en:\n{os.path.abspath(zip_path)}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"No se pudo descargar: {e}")

    def revisar_estatus_solicitud(self):
        """Consulta el SAT y actualiza en DB el estado de TODAS las solicitudes del RFC activo.

        Útil para refrescar el historial en bloque sin tener que abrir cada
        solicitud individualmente. Errores individuales se silencian para no
        interrumpir el ciclo. Al terminar recarga la tabla de solicitudes.
        """
        rfc = self.cb_rfcs_disponibles.currentText().split("-")[0]
        solicitudes = self.db.consultar(
            "SELECT id_solicitud FROM solicitudes WHERE solicitante = ?", (rfc,)
        )
        for (id_sol,) in solicitudes:
            try:
                response = self.sat_service.verificar_solicitud(id_sol)
                self.actualizar_respuesta_solicitud(id_sol, response)
            except Exception:
                pass
        self.mostrar_solicitudes(rfc)

    def consultar_solicitudes(self):
        """Retorna las solicitudes del RFC activo ordenadas por fecha descendente.

        Returns:
            Lista de tuplas (id_solicitud, fecha_inicial, fecha_final,
            fecha_creacion, cod_estatus, tipo_solicitud).
        """
        rfc = self.cb_rfcs_disponibles.currentText().split("-")[0]
        return self.db.consultar(
            """SELECT id_solicitud, fecha_inicial, fecha_final, fecha_creacion, cod_estatus, tipo_solicitud
               FROM solicitudes WHERE solicitante = ? ORDER BY fecha_creacion DESC""",
            (rfc,)
        )

    def manejo_icono_estatus_solicitud(self, estado):
        """Convierte un EstadoSolicitud en texto con ícono para mostrar en tabla.

        Args:
            estado: Valor de EstadoSolicitud (int o enum).

        Returns:
            Cadena con ícono y nombre legible (ej. '⏳ En proceso').
            Si el estado no está mapeado, retorna su representación str.
        """
        estados = {
            EstadoSolicitud.ACEPTADA:   "📋 Aceptada",
            EstadoSolicitud.EN_PROCESO: "⏳ En proceso",
            EstadoSolicitud.TERMINADA:  "✓ Terminada",
            EstadoSolicitud.ERROR:      "✗ Error",
            EstadoSolicitud.RECHAZADA:  "✗ Rechazada",
            EstadoSolicitud.VENCIDA:    "⚠ Vencida",
        }
        return estados.get(estado, str(estado))