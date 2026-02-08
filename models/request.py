from models import db
from datetime import datetime

class AccessRequest(db.Model):
    __tablename__ = "access_requests"

    id = db.Column(db.Integer, primary_key=True)

    record_id = db.Column(
        db.Integer,
        db.ForeignKey("medical_records.id"),
        nullable=False
    )

    patient_id = db.Column(
        db.Integer,
        db.ForeignKey("patients.id"),
        nullable=False
    )

    hospital_id = db.Column(
        db.Integer,
        db.ForeignKey("hospitals.id"),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="PENDING"
    )  # PENDING / APPROVED / REJECTED

    # NEW: patient code verified by hospital
    verified_by_hospital = db.Column(
        db.Boolean,
        default=False
    )

    verified_at = db.Column(
        db.DateTime,
        nullable=True
    )

    requested_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
