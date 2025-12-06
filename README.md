# Ahorcado Accesible

Juego del ahorcado totalmente accesible con lectores de pantalla (NVDA).

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecutar

```bash
python main.py
```

## Características

- 800 palabras en 8 categorías
- 3 niveles de dificultad (Fácil, Normal, Difícil)
- Sistema de pistas
- Gestión completa de palabras personalizadas (añadir, ver, eliminar)
- Crear y eliminar categorías personalizadas
- Efectos de sonido para feedback auditivo
- Totalmente navegable por teclado
- Compatible con NVDA

## Atajos de teclado

### Navegación
- **Tab**: Navegar entre controles
- **Enter**: Adivinar letra / Jugar

### Juego
- **Ctrl+N**: Nueva partida
- **Ctrl+I**: Volver al inicio
- **Ctrl+P**: Pedir pista
- **Ctrl+R**: Repetir estado actual

### Palabras
- **Ctrl+A**: Añadir palabras personalizadas

### Ayuda
- **F1**: Instrucciones
- **Alt+F4**: Salir

## Categorías incluidas

1. Animales (100 palabras)
2. Países (100 palabras)
3. Frutas (100 palabras)
4. Colores (100 palabras)
5. Deportes (100 palabras)
6. Profesiones (100 palabras)
7. Ciudades (100 palabras)
8. Comida (100 palabras)

## Añadir palabras personalizadas

1. Menú → Palabras → Añadir palabras
2. Selecciona categoría
3. Escribe palabras separadas por comas
4. Las palabras se guardan automáticamente en `custom_words.json`

## Crear nueva categoría

1. Menú → Palabras → Crear nueva categoría
2. Escribe el nombre
3. Añade palabras separadas por comas

## Eliminar palabras

1. Menú → Palabras → Eliminar palabras
2. Selecciona categoría
3. Marca las palabras a eliminar
4. Confirma

## Eliminar categoría

1. Menú → Palabras → Eliminar categoría
2. Selecciona la categoría personalizada
3. Confirma (solo elimina categorías personalizadas)

## Sonidos

El juego incluye efectos de sonido generados automáticamente:
- Tono agudo: Letra correcta
- Tono grave: Letra incorrecta
- Melodía ascendente: Victoria
- Melodía descendente: Derrota

---

Por krawid - 2025
