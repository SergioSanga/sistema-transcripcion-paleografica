# Instalación de Tesseract OCR en Windows

## Paso 1: Descargar Tesseract

1. Ve a: https://github.com/UB-Mannheim/tesseract/wiki
2. Descarga el instalador: **tesseract-ocr-w64-setup-5.3.x.exe** (versión más reciente)
3. Ejecuta el instalador

## Paso 2: Instalación

1. Acepta la licencia
2. **IMPORTANTE**: Durante la instalación, asegúrate de seleccionar:
   - ✅ Additional language data (download) → Spanish
   - ✅ Additional script data (download) → Spanish_old
3. Ruta de instalación sugerida: `C:\Program Files\Tesseract-OCR`
4. **MUY IMPORTANTE**: Marca la casilla "Add to PATH"

## Paso 3: Verificar instalación

Abre una nueva terminal (Command Prompt o PowerShell) y ejecuta:

```bash
tesseract --version
```

Deberías ver algo como:
```
tesseract v5.3.x
```

## Paso 4: Instalar pytesseract (Python wrapper)

```bash
pip install pytesseract
```

## Paso 5: Configurar ruta (si no se agregó al PATH)

Si `tesseract --version` no funciona, edita el archivo Python y agrega:

```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

## Enlaces útiles

- Tesseract para Windows: https://github.com/UB-Mannheim/tesseract/wiki
- Documentación: https://tesseract-ocr.github.io/
