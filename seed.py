"""Deterministic demo seed data for Enterprise AI Knowledge Assistant."""

from __future__ import annotations

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import config
from app import Base, Document
from ingestion import create_document
from embeddings import embed_texts
from models import DocumentChunk


DOCUMENTS = [
    {
        "title": "Chinh sach bao mat tai lieu noi bo",
        "content": (
            "Tat ca tai lieu noi bo phai duoc danh gia nhay cam truoc khi luu tru. "
            "Tai lieu duoc phan thanh ba muc: cong khai, noi bo, mat. Chi nhan vien co quyen nhom "
            "nhan_vien hoac cao hon moi duoc truy cap tai lieu noi bo. Tai lieu muc mat chi duoc "
            "quan ly va ban lanh dao truy cap. Viec sao chep tai lieu ra ben ngoai cong ty can "
            "duoc phe duyet bang van ban."
        ),
        "sensitivity": "internal",
        "allowed_groups": ["nhan_vien", "quan_ly"],
    },
    {
        "title": "Quy trinh xu ly khieu nai khach hang",
        "content": (
            "Khieu nai khach hang duoc nhan qua email, dien thoai hoac truc tiep tai giao dich diem. "
            "Buoc 1: ghi nhan khieu nao vao he thong va cap ma tham chieu. Buoc 2: phan loai muc do "
            "khẩn hoac thuong. Buoc 3: giao cho phong chuc nang xu ly trong 24 gio. Buoc 4: "
            "dap lai khach hang trong vong 3 ngay lam viec. Neu khong duoc giai quyet, khieu nao duoc "
            "dua cho giam doc."
        ),
        "sensitivity": "public",
        "allowed_groups": ["public"],
    },
    {
        "title": "Chia se du lieu va tai lieu mat voi ben thu ba",
        "content": (
            "Nhan vien tuyet duong khong duoc chia se tai lieu cap mat hoac confidential voi ben ngoai "
            "cong ty tru khi co Cam ket bao mat (NDA) va phe duyet tu phong phap ly. Viec chia se can "
            "duoc ghi nhat ky kiem toan. Vien chuc vi pham se bi xu ly theo quyet dinh lao dong."
        ),
        "sensitivity": "confidential",
        "allowed_groups": ["quan_ly"],
    },
]


def main():
    engine_ = create_engine(config.DATABASE_URL)
    Base.metadata.create_all(engine_)
    with Session(engine_) as db:
        existing_titles = {title for (title,) in db.query(Document.title).all()}
        added = 0
        for doc in DOCUMENTS:
            if doc["title"] in existing_titles:
                continue
            create_document(
                db,
                title=doc["title"],
                content=doc["content"],
                sensitivity=doc["sensitivity"],
                allowed_groups=doc["allowed_groups"],
                created_by="seed",
            )
            added += 1
        chunks = db.scalars(select(DocumentChunk)).all()
        vectors = embed_texts([chunk.content for chunk in chunks])
        for chunk, vector in zip(chunks, vectors):
            chunk.embedding = vector
        db.commit()
        print(f"Seeded {added} documents and refreshed {len(chunks)} chunk embeddings; "
              f"{len(existing_titles)} demo or existing documents were already present.")


if __name__ == "__main__":
    main()
