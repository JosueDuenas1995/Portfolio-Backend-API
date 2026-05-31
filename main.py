import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = FastAPI(title="Portfolio Backend API")

# Configurar CORS para que tu frontend pueda comunicarse con el backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://danielbolanos.com", "http://localhost:5500"], # Tu dominio y entorno local
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Modelo de datos que esperas recibir desde el formulario HTML
class ContactForm(BaseModel):
    email: EmailStr
    message: str

def send_email(form_data: ContactForm):
    try:
        # Configurar el mensaje
        msg = MIMEMultipart()
        msg['From'] = os.getenv("SMTP_USER")
        msg['To'] = os.getenv("RECEIVER_EMAIL")
        msg['Subject'] = "Nuevo mensaje de Portafolio"

        # Cuerpo del correo electrónico
        body = f"""
        Has recibido un nuevo mensaje desde tu portafolio web:
        
        Correo de contacto: {form_data.email}
        
        Mensaje:
        {form_data.message}
        """
        msg.attach(MIMEText(body, 'plain'))

        # Conectar al servidor SMTP y enviar
        server = smtplib.SMTP(os.getenv("SMTP_SERVER"), int(os.getenv("SMTP_PORT")))
        server.starttls() # Seguridad
        server.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"))
        server.sendmail(os.getenv("SMTP_USER"), os.getenv("RECEIVER_EMAIL"), msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"Error enviando correo: {e}")
        return False

@app.post("/api/contact", status_code=status.HTTP_200_OK)
async def contact_endpoint(form: ContactForm):
    # Enviar el correo de forma síncrona/directa
    email_success = send_email(form)
    
    if not email_success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo enviar el mensaje. Inténtalo más tarde."
        )
    
    return {"status": "success", "message": "¡Mensaje enviado correctamente!"}

@app.get("/")
def read_root():
    return {"status": "healthy", "service": "portfolio-backend"}