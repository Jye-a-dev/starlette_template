from datetime import UTC, datetime
from uuid import UUID

from src.common.exceptions import NotFoundError
from src.modules.example.models import ExampleRecord
from src.modules.example.schemas import ExampleCreate, ExampleOut, ExampleUpdate


class ExampleService:
    """In-memory CRUD service for Example resources."""

    def __init__(self) -> None:
        self._store: dict[UUID, ExampleRecord] = {}

    def list_examples(
        self,
        *,
        is_active: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[ExampleOut]:
        items = list(self._store.values())
        if is_active is not None:
            items = [item for item in items if item.is_active is is_active]
        sliced = items[offset : offset + limit]
        return [ExampleOut.model_validate(item) for item in sliced]

    def get_example(self, example_id: UUID) -> ExampleOut:
        record = self._store.get(example_id)
        if record is None:
            raise NotFoundError(f"Example '{example_id}' not found")
        return ExampleOut.model_validate(record)

    def create_example(self, payload: ExampleCreate) -> ExampleOut:
        record = ExampleRecord(
            name=payload.name,
            description=payload.description,
            is_active=payload.is_active,
        )
        self._store[record.id] = record
        return ExampleOut.model_validate(record)

    def update_example(self, example_id: UUID, payload: ExampleUpdate) -> ExampleOut:
        record = self._store.get(example_id)
        if record is None:
            raise NotFoundError(f"Example '{example_id}' not found")

        updates = payload.model_dump(exclude_unset=True)
        for field_name, field_value in updates.items():
            setattr(record, field_name, field_value)
        record.updated_at = datetime.now(UTC)
        return ExampleOut.model_validate(record)

    def delete_example(self, example_id: UUID) -> UUID:
        record = self._store.pop(example_id, None)
        if record is None:
            raise NotFoundError(f"Example '{example_id}' not found")
        return record.id


example_service = ExampleService()
