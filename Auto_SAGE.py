# open_library_tempprofile_sage.py
import os
import shutil
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException, TimeoutException, ElementClickInterceptedException

# ===================== CONFIG =====================
# Rutas
ORIGINAL_PROFILE = r"C:\Users\clare\AppData\Local\Google\Chrome\User Data\Profile 2"
TEMP_PROFILE = r"C:\Users\clare\bibliometria\chrome_temp_profile"
CHROMEDRIVER = r"C:\Users\clare\bibliometria\chromedriver\chromedriver.exe"
LIBRARY_URL = "https://library.uniquindio.edu.co/databases"

# ==============================
# PRINCIPAL
# ==============================



# ===================== PERFIL =====================
# 1) Borrar perfil temporal viejo
def limpiar_perfil():
    if os.path.exists(TEMP_PROFILE):
        print("Eliminando perfil temporal viejo...")
        shutil.rmtree(TEMP_PROFILE)

# 2) Copiar Profile 2 a temp (ignorando archivos en uso)
def copiar_perfil():
    print("Copiando Profile 2 a perfil temporal (esto puede tardar)...")
    def ignore_in_use(dir, files):
        ignore_list = []
        for f in files:
            if "Cookies" in f or "Sessions" in f or "Safe Browsing" in f:
                ignore_list.append(f)
                return ignore_list
    shutil.copytree(ORIGINAL_PROFILE, TEMP_PROFILE, ignore=ignore_in_use)


# ===================== SELENIUM =====================
options = webdriver.ChromeOptions()
options.add_argument(f"user-data-dir={TEMP_PROFILE}")
options.add_experimental_option("detach", True)

# Desactivar ventanas molestas de Chrome
options.add_argument("--disable-features=ChromeLabs,EnableEphemeralFlashPermission")
options.add_argument("--disable-popup-blocking")
options.add_argument("--disable-notifications")
options.add_argument("--no-first-run")
options.add_argument("--no-default-browser-check")
options.add_argument("--disable-features=ChromeWhatsNewUI,SignInProfileCreation")

service = Service(CHROMEDRIVER)
driver = webdriver.Chrome(service=service, options=options)
driver.maximize_window()

# ===================== FLUJO =====================
# 4) Abrir biblioteca
driver.get(LIBRARY_URL)
print(" Biblioteca abierta")

wait = WebDriverWait(driver, 20)

# 5) Click en "Fac. Ingeniería"
print(" Abriendo 'Fac. Ingeniería'...")
fac_ing_btn = wait.until(
    EC.presence_of_element_located((By.XPATH, "//h2[contains(text(),'Fac. Ingeniería')]"))
)
driver.execute_script("arguments[0].scrollIntoView(true);", fac_ing_btn)
time.sleep(1)
driver.execute_script("arguments[0].click();", fac_ing_btn)

# ===================== ABRIR SAGE =====================
print("Buscando 'SAGE REVISTAS - (DESCUBRIDOR)' con scroll progresivo...")
found = False
scroll_attempts = 0
while not found and scroll_attempts < 20:
    try:
        sage_btn = driver.find_element(
            By.XPATH,
            "//span[contains(translate(., 'abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), 'SAGE REVISTAS')]"
        )
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", sage_btn)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", sage_btn)
        print("✔ SAGE Revistas abierto correctamente.")
        found = True
    except (ElementClickInterceptedException, TimeoutException, NoSuchElementException):
        driver.execute_script("window.scrollBy(0, 300);")
        time.sleep(0.5)
        scroll_attempts += 1

if not found:
    print("⚠ No se pudo encontrar o clickear SAGE Revistas después de varios intentos.")

# ===================== LOGIN GOOGLE =====================
print(" Haciendo click en 'Iniciar sesión con Google'...")
google_btn = wait.until(EC.element_to_be_clickable((By.ID, "btn-google")))
time.sleep(1)
google_btn.click()

print(" Ingresando correo...")
email_input = wait.until(EC.presence_of_element_located((By.ID, "identifierId")))
email_input.clear()
email_input.send_keys("------------")
email_input.send_keys(Keys.ENTER)
time.sleep(3)

print(" Ingresando contraseña...")
password_input = wait.until(EC.presence_of_element_located((By.NAME, "Passwd")))
password_input.clear()
password_input.send_keys("----------")
password_input.send_keys(Keys.ENTER)

time.sleep(5)  # esperar carga

# ===================== BÚSQUEDA =====================
try:
    search_box = wait.until(
        EC.presence_of_element_located((By.XPATH, "//input[contains(@id,'AllField') and @type='search']"))
    )
    search_query = '"generative artificial intelligence"'
    search_box.clear()
    search_box.send_keys(search_query)
    search_box.send_keys(Keys.ENTER)
    print(f"✔ Cadena de búsqueda '{search_query}' ingresada en SAGE.")
except TimeoutException:
    print("⚠ No se encontró la caja de búsqueda en SAGE.")

time.sleep(3)

# ===================== EXPORTACIÓN =====================
NUM_PAGES = 3  
for page in range(1, NUM_PAGES + 1):
    print(f"\n=== Procesando página {page} ===")

    try:
        # Seleccionar todos los artículos
        select_all = wait.until(
            EC.element_to_be_clickable((By.ID, "action-bar-select-all"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", select_all)
        time.sleep(1)
        if not select_all.is_selected():
            driver.execute_script("arguments[0].click();", select_all)
        print("✔ Todos los artículos seleccionados en esta página")

        time.sleep(1)

        # Botón exportar
        export_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//span[normalize-space()='Export selected citations']"))
        )
        driver.execute_script("arguments[0].click();", export_btn)
        print("✔ Menú de exportación abierto")

        time.sleep(2)

        # Descargar RIS
        download_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//a[contains(text(),'Download citation')]"))
        )
        driver.execute_script("arguments[0].click();", download_link)
        print("✔ Exportación RIS iniciada")

        time.sleep(5)  # esperar descarga

        # --- Cerrar popup flotante con ESC ---
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        print("✔ Popup cerrado con ESC")
        time.sleep(2)

    except Exception as e:
        print(f"⚠ Error en la exportación de la página {page}: {e}")

    # Ir a la siguiente página
    if page < NUM_PAGES:
        try:
            next_btn = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//a[@aria-label='next']"))
            )
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", next_btn)
            time.sleep(1)
            driver.execute_script("arguments[0].click();", next_btn)
            print("➡ Pasando a la siguiente página...")
            time.sleep(5)
        except Exception as e:
            print(f"⚠ No se pudo pasar a la siguiente página: {e}")
            break

print("\n Proceso de exportación en SAGE terminado.")
