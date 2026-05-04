from dataclasses import dataclass

from datetime import date
from satcfdi.pacs import Environment
from satcfdi.models import Signer
from satcfdi.pacs.sat import SAT, TipoDescargaMasivaTerceros, EstadoSolicitud, EstadoComprobante, CodigoEstadoSolicitud
import base64
from typing import Optional

@dataclass
class SolicitudParams:
    """Parámetros necesarios para realizar una solicitud de descarga masiva al SAT.

    Attributes:
        fecha_inicial: Fecha de inicio del período a consultar.
        fecha_final: Fecha de fin del período a consultar (debe ser anterior a hoy).
        rfc_ordenante: RFC del contribuyente que realiza la solicitud.
        tipo_solicitud: Tipo de descarga (CFDI, Metadata, etc.).
        estado_comprobante: Filtro por estado del CFDI (Vigente, Cancelado, Todos).
    """
    fecha_inicial: date
    fecha_final: date
    rfc_ordenante: str
    tipo_solicitud: TipoDescargaMasivaTerceros
    estado_comprobante: EstadoComprobante


class SATService:
    """Capa de servicio para la comunicación con el portal de descarga masiva del SAT.

    Encapsula las llamadas a la librería satcfdi y expone únicamente las
    operaciones necesarias para el flujo de descarga: solicitar, verificar y
    descargar paquetes de CFDIs.

    Attributes:
        rfc: RFC del contribuyente autenticado (tomado del Signer).
    """

    def __init__(self, signer: Signer):
        """Inicializa la sesión con el SAT usando el certificado FIEL.

        Args:
            signer: Objeto Signer construido con el certificado (.cer),
                    llave privada (.key) y contraseña del contribuyente.
        """
        self._sat = SAT(signer=signer, environment=Environment.PRODUCTION)
        self.rfc = signer.rfc

    def solicitud_emitidas(self, params: SolicitudParams) -> dict:
        """Envía una solicitud de descarga de CFDIs emitidos por el RFC.

        Args:
            params: Parámetros de la solicitud (fechas, tipo, estado comprobante).

        Returns:
            dict con al menos 'IdSolicitud', 'CodEstatus' y 'Mensaje'.
        """
        response = self._sat.recover_comprobante_emitted_request(
            fecha_inicial=params.fecha_inicial,
            fecha_final=params.fecha_final,
            rfc_emisor=params.rfc_ordenante,
            tipo_solicitud=TipoDescargaMasivaTerceros.CFDI,
            estado_comprobante=params.estado_comprobante,
        )
        return response

    def solicitud_recibidas(self, params: SolicitudParams) -> dict:
        """Envía una solicitud de descarga de CFDIs recibidos por el RFC.

        Args:
            params: Parámetros de la solicitud (fechas, tipo, estado comprobante).

        Returns:
            dict con al menos 'IdSolicitud', 'CodEstatus' y 'Mensaje'.
        """
        response = self._sat.recover_comprobante_received_request(
            fecha_inicial=params.fecha_inicial,
            fecha_final=params.fecha_final,
            rfc_receptor=params.rfc_ordenante,
            tipo_solicitud=TipoDescargaMasivaTerceros.CFDI,
            estado_comprobante=params.estado_comprobante,
        )
        return response

    def verificar_solicitud(self, id_solicitud: str) -> dict:
        """Consulta el estado actual de una solicitud en el SAT.

        El SAT es asíncrono: la respuesta inicial rara vez es la definitiva.
        Debe llamarse repetidamente hasta obtener un EstadoSolicitud final
        (TERMINADA, RECHAZADA, ERROR o VENCIDA).

        Args:
            id_solicitud: UUID de la solicitud previamente registrada.

        Returns:
            dict con 'EstadoSolicitud', 'CodigoEstadoSolicitud', 'NumeroCFDIs',
            'IdsPaquetes' (lista, puede estar vacía) y 'Mensaje'.
        """
        return self._sat.recover_comprobante_status(id_solicitud)

    def descargar_paquete(self, id_paquete: str) -> tuple[dict, bytes]:
        """Descarga el contenido binario (ZIP) de un paquete de CFDIs.

        Solo disponible cuando EstadoSolicitud == TERMINADA e IdsPaquetes
        contiene el id_paquete solicitado.

        Args:
            id_paquete: Identificador del paquete devuelto por verificar_solicitud.

        Returns:
            Tupla (response_dict, bytes) donde bytes es el contenido del ZIP
            listo para escribirse a disco.
        """
        response, paquete = self._sat.recover_comprobante_download(id_paquete=id_paquete)
        return response, base64.b64decode(paquete)