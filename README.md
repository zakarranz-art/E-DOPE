# E-DOPE · app web

App web (un solo `index.html`) para crear perfiles de arma y munición, ver la tabla de correcciones y enviarlos al E-DOPE por Bluetooth (Bluefy en iPhone, Chrome en Android).

## Cuentas de usuario (opcional)

Con cuenta, los perfiles de cada usuario se guardan en la nube (Supabase), pasan a cualquier móvil donde entre y nadie más los ve. Sin configurar, la app funciona como antes, guardando solo en el navegador.

1. Crea un proyecto gratis en [supabase.com](https://supabase.com).
2. En **SQL Editor**, pega y ejecuta `supabase.sql`.
3. En **Authentication > URL Configuration**, pon como *Site URL* la dirección de la app (`https://zakarranz-art.github.io/E-DOPE/`).
4. En **Project Settings > API**, copia la *Project URL* y la clave *anon public* en `SUPABASE_URL` y `SUPABASE_ANON_KEY` de `index.html`.

La clave *anon* es pública a propósito; la seguridad la dan las reglas RLS de `supabase.sql`.

### Cómo funciona

- Cada cuenta tiene su propia copia local, así que en el campo de tiro funciona sin cobertura y sincroniza al volver la conexión.
- Si hay cambios en dos móviles, gana el último, perfil a perfil.
- La primera vez que entras, ofrece pasar a tu cuenta los perfiles que tenías sin cuenta en ese móvil.
- Al cerrar sesión, los perfiles de la cuenta se borran de ese móvil (siguen en la nube).
