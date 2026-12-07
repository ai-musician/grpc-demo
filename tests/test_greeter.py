from concurrent import futures
import grpc
import pytest
import greeter_pb2
import greeter_pb2_grpc
from server import GreeterServicer


@pytest.fixture(scope="module")
def grpc_stub():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=2))
    greeter_pb2_grpc.add_GreeterServicer_to_server(GreeterServicer(), server)
    port = server.add_insecure_port("127.0.0.1:0")
    server.start()
    with grpc.insecure_channel(f"127.0.0.1:{port}") as channel:
        yield greeter_pb2_grpc.GreeterStub(channel)
    server.stop(grace=None)


def test_say_hello_valid(grpc_stub):
    response = grpc_stub.SayHello(greeter_pb2.HelloRequest(name="World"), timeout=5.0)
    assert response.message == "Hello, World!"


def test_say_hello_empty_name(grpc_stub):
    with pytest.raises(grpc.RpcError) as exc_info:
        grpc_stub.SayHello(greeter_pb2.HelloRequest(name=""), timeout=5.0)
    assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT
    assert exc_info.value.details() == "name cannot be empty"