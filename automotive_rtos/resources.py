from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random
import threading
import time


@dataclass(frozen=True)
class CanMessage:
    source: str
    signal: str
    value: float


class SharedCanBus:
    def __init__(self) -> None:
        self._messages: list[CanMessage] = []
        self._lock = threading.Lock()

    def publish(self, message: CanMessage) -> None:
        with self._lock:
            self._messages.append(message)

    def snapshot(self) -> list[CanMessage]:
        with self._lock:
            return list(self._messages)


class SensorBuffer:
    def __init__(self, capacity: int = 5) -> None:
        self._buffer: deque[CanMessage] = deque(maxlen=capacity)
        self._empty_slots = threading.Semaphore(capacity)
        self._filled_slots = threading.Semaphore(0)
        self._mutex = threading.Lock()
        self._capacity = capacity

    def produce(self, message: CanMessage) -> None:
        self._empty_slots.acquire()
        with self._mutex:
            self._buffer.append(message)
        self._filled_slots.release()

    def consume(self) -> CanMessage:
        self._filled_slots.acquire()
        with self._mutex:
            message = self._buffer.popleft()
        self._empty_slots.release()
        return message

    @property
    def capacity(self) -> int:
        return self._capacity


def run_producer_consumer_demo(duration: float = 1.2) -> list[str]:
    buffer = SensorBuffer(capacity=4)
    bus = SharedCanBus()
    stop = threading.Event()
    logs: list[str] = []
    log_lock = threading.Lock()

    def log(message: str) -> None:
        with log_lock:
            logs.append(message)

    def sensor(name: str, signal: str, low: float, high: float) -> None:
        while not stop.is_set():
            value = round(random.uniform(low, high), 2)
            message = CanMessage(name, signal, value)
            buffer.produce(message)
            log(f"PRODUTOR {name}: gerou {signal}={value}")
            time.sleep(random.uniform(0.04, 0.12))

    def ecu_consumer() -> None:
        while not stop.is_set() or len(bus.snapshot()) < 8:
            message = buffer.consume()
            bus.publish(message)
            log(f"CONSUMIDOR ECU: gravou no barramento CAN {message.signal}={message.value}")
            time.sleep(0.07)
            if len(bus.snapshot()) >= 12:
                stop.set()
                break

    threads = [
        threading.Thread(target=sensor, args=("SensorRPM", "rpm", 700, 4500), daemon=True),
        threading.Thread(target=sensor, args=("SensorTemp", "temperatura", 70, 110), daemon=True),
        threading.Thread(target=sensor, args=("SensorFreio", "pressao_freio", 0, 100), daemon=True),
        threading.Thread(target=ecu_consumer, daemon=True),
    ]
    for thread in threads:
        thread.start()
    time.sleep(duration)
    stop.set()
    for thread in threads:
        thread.join(timeout=0.8)
    return logs[:30]


def demonstrate_race_condition(iterations: int = 20000) -> tuple[int, int]:
    shared_odometer = {"km_x1000": 0}

    def unsafe_increment() -> None:
        for _ in range(iterations):
            current = shared_odometer["km_x1000"]
            if current % 23 == 0:
                time.sleep(0)
            shared_odometer["km_x1000"] = current + 1

    threads = [threading.Thread(target=unsafe_increment) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    unsafe_result = shared_odometer["km_x1000"]

    shared_odometer["km_x1000"] = 0
    mutex = threading.Lock()

    def safe_increment() -> None:
        for _ in range(iterations):
            with mutex:
                shared_odometer["km_x1000"] += 1

    threads = [threading.Thread(target=safe_increment) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    safe_result = shared_odometer["km_x1000"]
    return unsafe_result, safe_result


class ResourceAllocator:
    def __init__(self) -> None:
        self._locks = {
            "CAN": threading.Lock(),
            "FLASH": threading.Lock(),
        }

    def unsafe_deadlock_demo(self) -> list[str]:
        logs: list[str] = []
        left = threading.Event()
        right = threading.Event()

        def task_a() -> None:
            with self._locks["CAN"]:
                logs.append("TarefaABS bloqueou CAN e espera FLASH")
                left.set()
                right.wait(timeout=0.2)
                acquired = self._locks["FLASH"].acquire(timeout=0.2)
                if not acquired:
                    logs.append("Deadlock detectado: TarefaABS nao conseguiu FLASH")
                    return
                self._locks["FLASH"].release()

        def task_b() -> None:
            with self._locks["FLASH"]:
                logs.append("TarefaLog bloqueou FLASH e espera CAN")
                right.set()
                left.wait(timeout=0.2)
                acquired = self._locks["CAN"].acquire(timeout=0.2)
                if not acquired:
                    logs.append("Deadlock detectado: TarefaLog nao conseguiu CAN")
                    return
                self._locks["CAN"].release()

        threads = [threading.Thread(target=task_a), threading.Thread(target=task_b)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return logs

    def ordered_prevention_demo(self) -> list[str]:
        logs: list[str] = []
        order = ["CAN", "FLASH"]

        def safe_task(name: str) -> None:
            first, second = [self._locks[item] for item in order]
            with first:
                logs.append(f"{name} bloqueou CAN")
                time.sleep(0.03)
                with second:
                    logs.append(f"{name} bloqueou FLASH e concluiu sem deadlock")

        threads = [threading.Thread(target=safe_task, args=("TarefaABS",)), threading.Thread(target=safe_task, args=("TarefaLog",))]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return logs

