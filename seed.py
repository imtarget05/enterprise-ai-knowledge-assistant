"""Deterministic demo seed data for Enterprise AI Knowledge Assistant."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import config
from app import Base, Document
from ingestion import create_document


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
        count = db.query(Document).count()
        if count:
            print(f"Seed skipped: {count} documents already exist.")
            return
        for doc in DOCUMENTS:
            create_document(
                db,
                title=doc["title"],
                content=doc["content"],
                sensitivity=doc["sensitivity"],
                allowed_groups=doc["allowed_groups"],
                created_by="seed",
            )
        db.commit()
        print(f"Seeded {len(DOCUMENTS)} documents.")


if __name__ == "__main__":
    main()
