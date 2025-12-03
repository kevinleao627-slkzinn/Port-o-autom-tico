from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from time import sleep
import traceback

def limpar_unicode(texto):
    # Remove emojis e caracteres não-BMP automaticamente
    return "".join(c for c in texto if ord(c) <= 0xFFFF)


# Inicializa navegador
driver = webdriver.Chrome()
driver.get("https://web.whatsapp.com/")

print("\n➡️  Escaneie o QR Code e aperte ENTER para continuar...")
input("Pressione ENTER quando estiver no chat do cliente...\n")

def enviar_resposta_whatsapp(texto):
    try:
        # Limpa emojis e caracteres fora do BMP
        texto_limpo = limpar_unicode(texto)

        campo = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//div[@contenteditable='true'][@data-tab='10']"))
        )

        campo.click()
        sleep(0.1)

        # digita sem caracteres que quebram o ChromeDriver
        campo.send_keys(texto_limpo)
        sleep(0.2)

        campo.send_keys(Keys.ENTER)

        print("📤 Mensagem enviada com sucesso!")

    except Exception as e:
        print("❌ Erro ao enviar mensagem:", e)
        traceback.print_exc()
