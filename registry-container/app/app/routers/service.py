import logging
from http import HTTPStatus
from typing import List

from fastapi import APIRouter
from pydantic import AnyHttpUrl

from app.dependencies.etcd import EtcdDep
from app.exceptions import ApiException
from app.models.requests.register import RegisterRequest
from app.models.responses.service import ServiceResponse

router = APIRouter(prefix="/service", tags=["Service Registry API"])


@router.put("", status_code=HTTPStatus.NO_CONTENT)
def register(request: RegisterRequest, etcd_client: EtcdDep) -> None:
    logging.info("Request: %s", request)
    etcd_client.put(f"/service/{request.service}", str(request.url))


@router.get("")
def get_all_services(etcd_client: EtcdDep) -> List[ServiceResponse]:
    result = etcd_client.get_prefix("/service/")
    response: List[ServiceResponse] = []
    for value, meta in result:
        url = AnyHttpUrl(bytes(value).decode())
        service = bytes(meta.key).decode().rpartition("/")[2]
        response.append(ServiceResponse(url=url, service=service))

    return response


@router.get("/{name}")
def get_service(name: str, etcd_client: EtcdDep) -> ServiceResponse:
    value, _ = etcd_client.get(f"/service/{name}")
    if not value:
        raise ApiException(HTTPStatus.NOT_FOUND, "Service not found.")

    return ServiceResponse(
        service=name,
        url=AnyHttpUrl(bytes(value).decode()),
    )


@router.delete("/{name}", status_code=HTTPStatus.NO_CONTENT)
def unregister(name: str, etcd_client: EtcdDep) -> None:
    etcd_client.delete(f"/service/{name}")
