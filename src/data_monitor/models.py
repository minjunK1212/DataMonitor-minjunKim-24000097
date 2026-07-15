from dataclasses import dataclass, field


@dataclass(frozen=True)
class Sample:
    sample_id: str
    name: str
    average_production_time: float
    yield_rate: float
    inventory: int


@dataclass(frozen=True)
class Order:
    order_id: str
    sample_id: str
    customer_name: str
    quantity: int
    status: str


@dataclass(frozen=True)
class ProductionQueueItem:
    order_id: str
    sample_id: str
    required_quantity: int
    production_quantity: int
    queue_position: int


@dataclass
class LoadResult:
    samples: list[Sample] = field(default_factory=list)
    orders: list[Order] = field(default_factory=list)
    production_queue: list[ProductionQueueItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
