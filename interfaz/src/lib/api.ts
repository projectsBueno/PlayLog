// Cliente de la API: la única parte de la interfaz que habla con el servidor de Python.
//
// fetch() es la función del navegador para hacer peticiones HTTP. Aquí la envolvemos para que:
//   - siempre se envíe y reciba JSON,
//   - los errores del servidor ({"detalle": "..."}) se conviertan en un ErrorApi con ese mensaje,
//   - si hace falta contraseña, la app se entere y muestre la pantalla de acceso.

export class ErrorApi extends Error {
  constructor(
    public estado: number,
    mensaje: string,
    public codigo?: string,
  ) {
    super(mensaje);
  }
}

/** Se llama cuando el servidor responde "necesitas iniciar sesión" (lo usa el estado global). */
let alPerderSesion: () => void = () => {};
export function cuandoFalteSesion(funcion: () => void) {
  alPerderSesion = funcion;
}

/** Cada respuesta trae la "versión de los datos" (cabecera X-Playlog-Version): ver estado.svelte.ts. */
let alRecibirVersion: (version: string) => void = () => {};
export function cuandoLlegueVersion(funcion: (version: string) => void) {
  alRecibirVersion = funcion;
}

async function peticion<T>(metodo: string, url: string, cuerpo?: unknown): Promise<T> {
  const opciones: RequestInit = { method: metodo, headers: {}, credentials: 'same-origin' };
  if (cuerpo instanceof FormData) {
    opciones.body = cuerpo; // el navegador pone él solo el tipo "multipart/form-data"
  } else if (cuerpo !== undefined) {
    opciones.body = JSON.stringify(cuerpo);
    (opciones.headers as Record<string, string>)['Content-Type'] = 'application/json';
  }

  let respuesta: Response;
  try {
    respuesta = await fetch(url, opciones);
  } catch {
    throw new ErrorApi(0, 'No hay conexión con Playlog. ¿Está encendido el ordenador donde se ejecuta?', 'sin_conexion');
  }

  const version = respuesta.headers.get('x-playlog-version');
  if (version && metodo !== 'GET') alRecibirVersion(version);

  if (respuesta.status === 204) return undefined as T;
  const tipo = respuesta.headers.get('content-type') ?? '';
  const datos = tipo.includes('application/json') ? await respuesta.json().catch(() => null) : null;

  if (!respuesta.ok) {
    if (respuesta.status === 401 && datos?.codigo === 'sin_sesion') alPerderSesion();
    throw new ErrorApi(respuesta.status, datos?.detalle ?? `Error ${respuesta.status} del servidor`, datos?.codigo);
  }
  return datos as T;
}

export const api = {
  get: <T>(url: string) => peticion<T>('GET', url),
  post: <T>(url: string, cuerpo?: unknown) => peticion<T>('POST', url, cuerpo ?? {}),
  put: <T>(url: string, cuerpo: unknown) => peticion<T>('PUT', url, cuerpo),
  patch: <T>(url: string, cuerpo: unknown) => peticion<T>('PATCH', url, cuerpo),
  delete: <T>(url: string) => peticion<T>('DELETE', url),
  subir: <T>(url: string, formulario: FormData) => peticion<T>('POST', url, formulario),
};

/** Mensaje legible de cualquier error (para enseñarlo en un aviso). */
export function mensajeDeError(error: unknown): string {
  if (error instanceof ErrorApi) return error.message;
  if (error instanceof Error) return error.message;
  return 'Algo ha fallado. Inténtalo de nuevo.';
}
