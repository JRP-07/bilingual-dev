# English–Spanish glossary and style for developers

Use this when writing Spanish docs, commit messages or UI text. If the project already uses a different term consistently, the project wins: consistency inside one project matters more than this list.

## Contents

- Terms developers keep in English
- Terms with a standard Spanish translation
- UI vocabulary
- Typography and style
- Common mistakes

## Terms developers keep in English

Use them as-is in docs and commits, in roman type (no italics needed in docs), with Spanish articles: *el commit*, *la branch* or *la rama*, *el pull request*.

| Term | Note |
|---|---|
| commit | verb: *hacer commit*; plural *commits* |
| pull request, merge request | *abrir un pull request*; *PR* is fine after the first mention |
| merge, rebase, cherry-pick | *hacer merge*; *fusionar* also works |
| push, pull, fetch | *hacer push*; avoid *pushear* in formal docs |
| framework, frontend, backend, full stack | |
| endpoint, token, hash, log | *registro* also works for log |
| bug | *error* or *fallo* in user-facing text |
| issue | in GitHub context; *incidencia* in formal docs |
| release | *versión* or *lanzamiento* in user-facing text |
| hook, callback, middleware, plugin | |
| script, shell, prompt | |

## Terms with a standard Spanish translation

| English | Spanish | Avoid |
|---|---|---|
| branch | rama | brancha |
| repository | repositorio | |
| deploy | desplegar, despliegue | deployar |
| build (noun) | compilación, build | |
| test (noun / verb) | prueba / probar | testear (informal is fine in commits) |
| feature | funcionalidad, función | feature in user-facing text |
| setting(s) | configuración, ajustes | settings |
| default | predeterminado, por defecto | por default |
| file / folder | archivo / carpeta | fichero (Spain only), directorio is fine in CLI docs |
| download / upload | descargar / subir | |
| update / upgrade | actualizar | upgradear |
| install | instalar | |
| run | ejecutar | correr (informal, Latin America) |
| environment variable | variable de entorno | variable de ambiente |
| dependency | dependencia | |
| command line | línea de comandos, terminal | |
| key (API key) | clave (de API) | llave |
| password | contraseña | password, clave in UI |
| sign in / sign out | iniciar sesión / cerrar sesión | loguearse |
| sign up | registrarse, crear cuenta | |
| user | usuario | |
| dashboard | panel | dashboard in user-facing text |
| backup | copia de seguridad, respaldo | |
| performance | rendimiento | performance |
| support (feature support) | compatibilidad, admitir | soportar (calque) |
| issue tracker | gestor de incidencias | |

## UI vocabulary

| English | Spanish |
|---|---|
| Save / Cancel / Delete | Guardar / Cancelar / Eliminar |
| Edit / Close / Back / Next | Editar / Cerrar / Atrás / Siguiente |
| Submit / Send | Enviar |
| Search | Buscar |
| Loading… | Cargando… |
| Retry | Reintentar |
| Learn more | Más información |
| Something went wrong | Algo salió mal |
| Are you sure? | ¿Seguro que quieres continuar? |
| Required field | Campo obligatorio |
| Welcome | Te damos la bienvenida (neutral) |
| Sign in with Google | Iniciar sesión con Google |

## Typography and style

- Opening marks: `¿…?` and `¡…!`, always both.
- Accents and ñ everywhere, including commits, headings and alt text. Capital letters keep accents: *Índice*, *Él*.
- Headings in sentence case: *Guía de instalación*, not *Guía De Instalación*.
- Months, weekdays and languages in lower case: *lunes*, *enero*, *español*.
- Numbers: follow the locale of the audience in prose (`1.234,5` in Spain and much of South America, `1,234.5` in Mexico and Central America); in code and docs about code, keep the code's format. Avoid ambiguity by writing *1234,5* or using the locale formatter in apps.
- Quotes: in docs, plain double quotes are fine; in formal text, « » or “ ” consistently.
- Ellipsis: the single character `…` in UI text.
- Address: *tú* in docs and most apps; *usted* only if the product already uses it. Never mix both in one product.
- Neutral wording works across countries: avoid *vale*, *chévere*, *ahorita*, *coger*, and voseo in docs (fine in a product aimed at one country).

## Common mistakes

| Mistake | Better |
|---|---|
| *Aplicar cambios a la branch* | *Aplicar cambios a la rama* (or keep *branch* consistently) |
| *Esta función soporta archivos PDF* | *Esta función admite archivos PDF* |
| *En orden de instalar…* (in order to) | *Para instalar…* |
| *Eventualmente falla* (eventually) | *Al final falla* / *Puede fallar* |
| *Librería* (library) | *Biblioteca* is correct; *librería* is accepted in dev speech, keep one |
| *Remover* (remove) | *Eliminar*, *quitar* |
| *Aplicación* for application form | *Solicitud* |
| *Realizar* everywhere | Use the specific verb: *crear*, *hacer*, *ejecutar* |
| Gerund titles (*Instalando*) | Infinitive or noun (*Instalar*, *Instalación*) |
| Passive *Fue creado por* | Active *Lo creó*, or *se creó* |
