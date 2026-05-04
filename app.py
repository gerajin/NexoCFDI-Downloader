from PySide6.QtWidgets import (
    QApplication, )
#    QMainWindow, QPushButton, 
#    QLabel, QLineEdit,QVBoxLayout, QWidget,
#    QSizePolicy, QComboBox, QCalendarWidget,
#    QTableWidget, QFrame, QRadioButton, QStatusBar,
#    QToolButton, QDialogButtonBox,QFileDialog, QMessageBox
#    
#    )
#
#from PyQt6.QtCore  import QSize, Qt, QRect, QCoreApplication
#from PyQt6.QtGui import QIcon
#from sqlite3 import IntegrityError

from db import crear_tabla_rfc, Database
#from satcfdi.models.rfc import RFC

from programa_principal import ProgramaPrincipal
#from alta_rfc import AltaRFC

crear_tabla_rfc()

db = Database()

app = QApplication([])

window = ProgramaPrincipal(db)
window.show()
app.exec()
