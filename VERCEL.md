# Publicar MomioLab en Vercel

## Conectar el repositorio

1. Inicia sesión en [Vercel](https://vercel.com/) y elige **Add New → Project**.
2. Conecta GitHub y selecciona `pai-santiago/MomioLab-Champions-IA`.
3. Deja **Root Directory** en `./` (la raíz del repositorio), Framework Preset en **Other** y no cambies la configuración de `vercel.json`.
4. En **Environment Variables**, crea `FOOTBALL_DATA_TOKEN` y pega el token de football-data.org directamente en Vercel. Usa Preview y Production.
5. Pulsa **Deploy**. Al terminar, Vercel mostrará el dominio del proyecto.

La página es estática y el backend/API se ejecuta con una función Python. El historial `champions_matches.csv` se incluye en el paquete de la función. Si no agregas el token, los modelos y la presentación funcionan; solo queda desactivado el calendario actualizado.

## Enlace a la presentación

El identificador `#presentacion` es un fragmento del navegador y no requiere una ruta aparte. Cuando Vercel asigne el dominio, comparte:

```text
https://TU-DOMINIO.vercel.app/#presentacion
```

El sitio local, mientras `python pagina/server.py` esté activo, es:

```text
http://127.0.0.1:4180/#presentacion
```

## Si GitHub ya está conectado a Vercel

Cada push a la rama de producción puede iniciar una nueva publicación automáticamente. En ese caso, una vez que los cambios estén en `main`, revisa **Deployments** en Vercel y copia el dominio que aparece en el deployment exitoso.
