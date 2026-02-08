import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import current_app

from models import db
from models.hospital import Hospital
from models.medical_record import MedicalRecord
from models.request import AccessRequest
from models.patient import Patient

from services.encryption import encrypt_data
from services.code_generator import verify_code

def get_hospital_by_user(user_id):
    """
    Fetch hospital mapped to logged-in hospital user
    """
    return Hospital.query.filter_by(user_id=user_id).first()

def upload_medical_record(hospital_id, patient_id, title, file):
    """
    Encrypt and store a medical record uploaded by hospital
    """

    base_path = current_app.config["UPLOAD_FOLDER"]

    folder_path = os.path.join(
        base_path,
        f"hospital_{hospital_id}",
        f"patient_{patient_id}"
    )

    os.makedirs(folder_path, exist_ok=True)

    # Encrypt file content
    encrypted_data = encrypt_data(file.read())

    filename = secure_filename(file.filename)
    file_path = os.path.join(folder_path, filename)

    with open(file_path, "wb") as f:
        f.write(encrypted_data)

    record = MedicalRecord(
        hospital_id=hospital_id,
        patient_id=patient_id,
        title=title,
        record_label=title,
        file_path=file_path,
        uploaded_at=datetime.utcnow()
    )

    db.session.add(record)
    db.session.commit()

    return record

def get_records_for_hospital(hospital_id):
    """
    Fetch all medical records uploaded by hospital
    """
    return MedicalRecord.query.filter_by(
        hospital_id=hospital_id
    ).order_by(MedicalRecord.uploaded_at.desc()).all()

def get_requests_for_hospital(hospital_id):
    """
    Fetch all access requests related to hospital
    """
    return AccessRequest.query.filter_by(
        hospital_id=hospital_id
    ).order_by(AccessRequest.requested_at.desc()).all()

def approve_access_request(request_id, patient_code):
    """
    Approve access request after verifying patient code
    """

    req = AccessRequest.query.get(request_id)
    if not req:
        return False, "Access request not found"

    patient = Patient.query.get(req.patient_id)
    if not patient:
        return False, "Patient not found"

    # Verify patient code
    if not verify_code(patient_code, patient.patient_code_hash):
        return False, "Invalid patient verification code"

    req.status = "APPROVED"
    req.verified_by_hospital = True
    req.verified_at = datetime.utcnow()

    db.session.commit()
    return True, "Access request approved"


def reject_access_request(request_id):
    """
    Reject an access request
    """

    req = AccessRequest.query.get(request_id)
    if not req:
        return False, "Access request not found"

    req.status = "REJECTED"
    req.verified_by_hospital = False
    req.verified_at = None

    db.session.commit()
    return True, "Access request rejected"
