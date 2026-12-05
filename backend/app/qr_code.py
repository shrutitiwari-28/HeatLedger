import qrcode
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
QR_DIR = BASE_DIR / "evidence" / "qr_codes"

QR_DIR.mkdir(parents=True, exist_ok=True)


def generate_qr(record_id, verification_url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(verification_url)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    qr_path = QR_DIR / f"{record_id}.png"
    image.save(qr_path)

    return str(qr_path)