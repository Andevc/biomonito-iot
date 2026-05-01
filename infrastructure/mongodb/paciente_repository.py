from infrastructure.mongodb.connection import get_db


def insertar(doc: dict) -> None:
    db = get_db()
    db.pacientes.replace_one({"_id": doc["_id"]}, doc, upsert=True)


def listar_todos() -> list[dict]:
    db = get_db()
    return list(db.pacientes.find({}, {"_id": 0}))


def obtener(paciente_id: str) -> dict | None:
    db = get_db()
    return db.pacientes.find_one({"paciente_id": paciente_id}, {"_id": 0})
