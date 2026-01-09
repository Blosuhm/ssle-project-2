from typing import Annotated

import etcd3
from etcd3.client import Etcd3Client
from fastapi import Depends

_client = etcd3.client()


def get_etcd():
    return _client


EtcdDep = Annotated[Etcd3Client, Depends(get_etcd)]
