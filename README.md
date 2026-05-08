# Port Killer 🎯

Una herramienta gráfica sencilla y eficaz para identificar y liberar puertos ocupados en el sistema.

---

## 🛠️ Requisitos previos

Antes de comenzar, asegúrate de tener instalado:
* **Python 3.8** o superior.
* Acceso a la terminal con permisos de administrador (necesario para matar procesos).

---

## 🚀 Instalación y Configuración

1. **Clona el repositorio**:
   ```bash
   git clone https://github.com/Yaqui-Sieras/port_killer.git
   cd port_killer
   ```

2. **Crea y activa un entorno virtual**:
    ```bash
    python3 -m venv .venv
    # En Linux/macOS:
    source .venv/bin/activate
    # En Windows:
    .venv\Scripts\activate
    ```
    
3. **Instala las dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

---
    
## 💻 Uso
**Para ejecutar la herramienta, simplemente corre el script principal**:
    ```bash
    python main.py
    ```

---

## 📄 Archivos del Proyecto
- main.py: Lógica principal de la aplicación.

- .env: Configuración de variables de entorno (no incluido en el repositorio por seguridad).

- .gitignore: Define qué archivos no se deben subir a GitHub (como .venv o .env).

- requirements.txt: Lista de librerías necesarias para que el proyecto funcione.

---

## 🛡️ Notas de Seguridad
Este proyecto incluye un archivo .gitignore para evitar subir información sensible. Asegúrate de que tu archivo .env personal nunca sea subido a repositorios públicos.

---

## ✒️ Autor
**Yaqui - Desarrollo inicial - [Yaqui-Sieras](https://github.com/Yaqui-Sieras/)**
