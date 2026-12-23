'use strict';

/*
 * Mutua SafeVita — app.js
 * JavaScript propio, sin librerías. Se carga con `defer` en las tres páginas.
 *
 * Contenido:
 *   1. Menú móvil y desplegables
 *   2. Panel de contacto (<dialog>)
 *   3. Utilidades de formularios (errores, botón de envío, peticiones)
 *   4. Formulario de reserva de cita  -> POST /api/reserva (JSON)
 *   5. Formulario de candidatura      -> POST /api/empleo  (multipart/form-data)
 *
 * Regla de seguridad: nunca construimos marcado HTML con datos.
 * Todo lo que viene del usuario o del servidor se pinta con textContent,
 * y los atributos con setAttribute.
 */

const API = {
  reserva: '/api/reserva',
  empleo: '/api/empleo',
};

const EMAIL_CONTACTO = 'Safevita.info@mutuasafevita.es';
const MAX_CV_BYTES = 5 * 1024 * 1024; // 5 MB
const EXTENSIONES_CV = ['pdf', 'doc', 'docx'];

// Marca que hay JavaScript: el CSS muestra entonces el botón de menú móvil.
document.documentElement.classList.add('js');

function $(selector, contexto = document) {
  return contexto.querySelector(selector);
}

function $$(selector, contexto = document) {
  return Array.from(contexto.querySelectorAll(selector));
}

/* ============================================================
 * 1. Menú móvil y desplegables
 * ============================================================ */

function initMenu() {
  const boton = $('.nav-toggle');
  const nav = $('#menu-principal');
  if (!boton || !nav) return;

  const textoBoton = $('.nav-toggle-text', boton);

  function abrirMenu(abierto) {
    boton.setAttribute('aria-expanded', String(abierto));
    nav.classList.toggle('is-open', abierto);
    if (textoBoton) textoBoton.textContent = abierto ? 'Cerrar' : 'Menú';
    if (!abierto) $$('.nav-group[open]', nav).forEach((grupo) => { grupo.open = false; });
  }

  boton.addEventListener('click', () => {
    abrirMenu(boton.getAttribute('aria-expanded') !== 'true');
  });

  // Al pulsar un enlace del menú en móvil, se cierra el panel.
  nav.addEventListener('click', (evento) => {
    if (evento.target.closest('a')) abrirMenu(false);
  });

  document.addEventListener('keydown', (evento) => {
    if (evento.key === 'Escape' && boton.getAttribute('aria-expanded') === 'true') {
      abrirMenu(false);
      boton.focus();
    }
  });
}

function initDesplegables() {
  const grupos = $$('.nav-group');

  // Solo un desplegable abierto a la vez.
  grupos.forEach((grupo) => {
    grupo.addEventListener('toggle', () => {
      if (grupo.open) grupos.forEach((otro) => { if (otro !== grupo) otro.open = false; });
    });
  });

  // Clic fuera o Escape: se cierran.
  document.addEventListener('click', (evento) => {
    if (!evento.target.closest('.nav-group')) grupos.forEach((grupo) => { grupo.open = false; });
  });

  document.addEventListener('keydown', (evento) => {
    if (evento.key !== 'Escape') return;
    const abierto = grupos.find((grupo) => grupo.open);
    if (abierto) {
      abierto.open = false;
      const resumen = $('summary', abierto);
      if (resumen) resumen.focus();
    }
  });
}

/* ============================================================
 * 2. Panel de contacto con <dialog> nativo
 * ============================================================ */

function initPanelContacto() {
  const dialogo = $('#panel-contacto');
  if (!dialogo) return;

  // Navegadores muy antiguos sin <dialog>: el botón lleva al pie de contacto.
  if (typeof dialogo.showModal !== 'function') {
    $$('[data-open-dialog="panel-contacto"]').forEach((boton) => {
      boton.addEventListener('click', () => { window.location.hash = '#contacto'; });
    });
    return;
  }

  $$('[data-open-dialog="panel-contacto"]').forEach((boton) => {
    boton.addEventListener('click', () => dialogo.showModal());
  });

  $$('[data-close-dialog]', dialogo).forEach((boton) => {
    boton.addEventListener('click', () => dialogo.close());
  });

  // Clic en el fondo oscuro (fuera del contenido) = cerrar.
  dialogo.addEventListener('click', (evento) => {
    if (evento.target === dialogo) dialogo.close();
  });
  // La tecla Escape la gestiona el propio <dialog>.
}

/* ============================================================
 * 3. Utilidades de formularios
 * ============================================================ */

function hoyISO() {
  const ahora = new Date();
  const mes = String(ahora.getMonth() + 1).padStart(2, '0');
  const dia = String(ahora.getDate()).padStart(2, '0');
  return `${ahora.getFullYear()}-${mes}-${dia}`;
}

function etiquetaDe(campo) {
  const etiqueta = campo.id ? document.querySelector(`label[for="${campo.id}"]`) : null;
  if (!etiqueta) return campo.name || 'campo';
  return etiqueta.textContent.replace('*', '').trim();
}

// Traduce los mensajes nativos del navegador (validity) a texto en español.
function mensajeDeValidez(campo) {
  const v = campo.validity;
  if (v.valueMissing) return `El campo «${etiquetaDe(campo)}» es obligatorio.`;
  if (v.tooShort) return `Debe tener al menos ${campo.minLength} caracteres.`;
  if (v.tooLong) return `No puede superar los ${campo.maxLength} caracteres.`;
  if (v.typeMismatch && campo.type === 'email') return 'Escribe un correo válido, por ejemplo nombre@dominio.com.';
  if (v.typeMismatch && campo.type === 'url') return 'Escribe una dirección completa que empiece por https://';
  if (v.patternMismatch) return campo.dataset.errorPattern || 'El formato no es válido.';
  if (v.badInput) return 'El valor no es válido.';
  if (v.rangeUnderflow && campo.type === 'date') return 'La fecha debe ser hoy o posterior.';
  if (v.rangeUnderflow) return 'El valor es demasiado bajo.';
  if (v.rangeOverflow) return 'El valor es demasiado alto.';
  if (v.stepMismatch) return 'El valor no es válido.';
  return '';
}

function marcarError(bloque, mensaje) {
  const parrafo = $('.field-error', bloque);
  if (!parrafo) return;
  parrafo.textContent = mensaje; // textContent: seguro frente a XSS
  parrafo.hidden = false;
  bloque.classList.add('has-error');
  if (bloque.matches('fieldset')) {
    bloque.setAttribute('aria-invalid', 'true');
  } else {
    const control = $('input, select, textarea', bloque);
    if (control) control.setAttribute('aria-invalid', 'true');
  }
}

function limpiarError(bloque) {
  const parrafo = $('.field-error', bloque);
  if (parrafo) {
    parrafo.hidden = true;
    parrafo.textContent = '';
  }
  bloque.classList.remove('has-error');
  bloque.removeAttribute('aria-invalid');
  $$('[aria-invalid="true"]', bloque).forEach((control) => control.removeAttribute('aria-invalid'));
}

function limpiarErrores(formulario) {
  $$('.has-error', formulario).forEach((bloque) => limpiarError(bloque));
}

// Si la persona corrige un campo con error, se quita el aviso de ese campo.
function limpiarErrorSiAplica(campo) {
  if (!(campo instanceof HTMLElement) || !campo.matches('input, select, textarea')) return;
  const bloque = campo.closest('.field-group, .field');
  if (bloque && bloque.classList.contains('has-error')) limpiarError(bloque);
}

function mostrarErrores(errores, avisos) {
  errores.forEach(({ bloque, mensaje }) => marcarError(bloque, mensaje));
  const primero = errores[0];
  if (primero && primero.campo) primero.campo.focus();
  if (avisos) {
    const total = errores.length;
    avisos.textContent = `Revisa el formulario: hay ${total} ${total === 1 ? 'campo por corregir' : 'campos por corregir'}.`;
  }
}

function bloquearBoton(boton, bloqueado, textoCargando) {
  if (!boton) return;
  if (bloqueado) {
    boton.dataset.textoOriginal = boton.textContent;
    boton.textContent = textoCargando || 'Enviando…'; // textContent: seguro frente a XSS
    boton.disabled = true;
    boton.setAttribute('aria-busy', 'true');
  } else {
    boton.textContent = boton.dataset.textoOriginal || boton.textContent;
    boton.disabled = false;
    boton.removeAttribute('aria-busy');
    delete boton.dataset.textoOriginal;
  }
}

function ocultarAlerta(alerta) {
  if (alerta) alerta.hidden = true;
}

function mostrarExito(alerta, textoEl, codigoEl, respuesta) {
  if (!alerta) return;
  textoEl.textContent = typeof respuesta.mensaje === 'string' && respuesta.mensaje
    ? respuesta.mensaje
    : 'Hemos recibido tu solicitud correctamente.';
  if (codigoEl) {
    const linea = codigoEl.closest('p');
    if (respuesta.codigo) {
      codigoEl.textContent = String(respuesta.codigo);
      if (linea) linea.hidden = false;
    } else if (linea) {
      linea.hidden = true;
    }
  }
  alerta.hidden = false;
  alerta.focus();
}

function mostrarErrorEnvio(alerta, textoEl, mensaje) {
  if (!alerta) return;
  textoEl.textContent = mensaje;
  alerta.hidden = false;
  alerta.focus();
}

// Petición fetch con manejo común de errores.
// Contrato acordado con n8n: éxito = HTTP 2xx + { ok: true, mensaje, codigo? }.
async function pedirJSON(url, opciones) {
  let respuesta;
  try {
    respuesta = await fetch(url, opciones);
  } catch (error) {
    throw new Error(`No hemos podido conectar con el servicio de envío. Comprueba tu conexión e inténtalo de nuevo. Si el problema continúa, escríbenos a ${EMAIL_CONTACTO}.`);
  }

  let datos = null;
  try {
    datos = await respuesta.json();
  } catch (error) {
    datos = null;
  }

  if (!respuesta.ok || !datos || datos.ok !== true) {
    const detalle = datos && typeof datos.mensaje === 'string' && datos.mensaje
      ? datos.mensaje
      : 'No hemos podido tramitar tu solicitud.';
    throw new Error(`${detalle} Si el problema continúa, escríbenos a ${EMAIL_CONTACTO}.`);
  }
  return datos;
}

/* ============================================================
 * 4. Formulario de reserva de cita
 * ============================================================ */

function validarReserva(formulario) {
  const errores = [];
  const agregar = (campo, mensaje) => {
    const bloque = campo.closest('.field-group, .field');
    if (bloque && mensaje) errores.push({ bloque, campo, mensaje });
  };

  // Campos de texto: obligatorios, tipo, longitud mínima y patrón del teléfono.
  ['nombre', 'apellidos', 'telefono', 'email'].forEach((nombre) => {
    const campo = formulario.elements[nombre];
    agregar(campo, mensajeDeValidez(campo));
  });

  // Beneficiario: grupo de radios, debe haber uno marcado.
  const radios = $$('input[name="beneficiario"]', formulario);
  if (!radios.some((radio) => radio.checked)) {
    agregar(radios[0], 'Indica para quién es la reserva.');
  }

  // Especialidad y médico.
  const medico = formulario.elements.medico;
  if (!medico.value) agregar(medico, 'Selecciona una especialidad y un médico.');

  // Fecha: obligatoria y no anterior a hoy.
  const fecha = formulario.elements.fecha;
  let mensajeFecha = mensajeDeValidez(fecha);
  if (!mensajeFecha && fecha.value < hoyISO()) {
    mensajeFecha = 'La fecha debe ser hoy o posterior.';
  }
  agregar(fecha, mensajeFecha);

  // Franjas: al menos una marcada.
  const franjas = $$('input[name="franjas"]', formulario);
  if (!franjas.some((franja) => franja.checked)) {
    agregar(franjas[0], 'Elige al menos una franja horaria: mañanas o tardes.');
  }

  // Privacidad.
  const privacidad = formulario.elements.privacidad;
  if (!privacidad.checked) {
    agregar(privacidad, 'Debes aceptar la política de privacidad para enviar la solicitud.');
  }

  return errores;
}

// Construye el JSON que se enviará a n8n (contrato de specs/02-reserva-cita.md).
function datosReserva(formulario) {
  const select = formulario.elements.medico;
  const opcion = select.options[select.selectedIndex];
  const grupo = opcion ? opcion.parentElement : null;
  const beneficiario = $('input[name="beneficiario"]:checked', formulario);

  return {
    nombre: formulario.elements.nombre.value.trim(),
    apellidos: formulario.elements.apellidos.value.trim(),
    telefono: formulario.elements.telefono.value.trim(),
    email: formulario.elements.email.value.trim(),
    beneficiario: beneficiario ? beneficiario.value : '',
    especialidad: grupo && grupo.dataset ? grupo.dataset.especialidad || '' : '',
    especialidad_nombre: grupo && grupo.label ? grupo.label : '',
    medico: select.value,
    medico_nombre: opcion ? opcion.textContent.trim() : '',
    fecha: formulario.elements.fecha.value,
    franjas: $$('input[name="franjas"]:checked', formulario).map((franja) => franja.value),
    mensaje: formulario.elements.mensaje.value.trim(),
    privacidad: formulario.elements.privacidad.checked,
    website: formulario.elements.website.value, // honeypot: debe ir vacío
  };
}

function initReserva() {
  const formulario = $('#form-reserva');
  if (!formulario) return;

  const alertaExito = $('#reserva-exito');
  const alertaError = $('#reserva-error');
  const avisos = $('#reserva-avisos');
  const fecha = formulario.elements.fecha;
  fecha.min = hoyISO();

  // Preselección desde la portada: reservaOnline.html?especialidad=cardiologia
  const parametro = new URLSearchParams(window.location.search).get('especialidad');
  const avisoEspecialidad = $('#aviso-especialidad');
  if (parametro) {
    const grupo = $$('optgroup', formulario.elements.medico).find((g) => g.dataset.especialidad === parametro);
    const primeraOpcion = grupo ? grupo.querySelector('option') : null;
    if (primeraOpcion) {
      formulario.elements.medico.value = primeraOpcion.value;
      if (avisoEspecialidad) {
        avisoEspecialidad.textContent = `Hemos preseleccionado ${grupo.label} (${primeraOpcion.textContent}). Puedes cambiarlo en la lista.`;
        avisoEspecialidad.hidden = false;
      }
    }
  }

  formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    limpiarErrores(formulario);
    if (avisos) avisos.textContent = '';
    ocultarAlerta(alertaExito);
    ocultarAlerta(alertaError);

    const errores = validarReserva(formulario);
    if (errores.length > 0) {
      mostrarErrores(errores, avisos);
      return;
    }

    const boton = $('button[type="submit"]', formulario);
    bloquearBoton(boton, true, 'Enviando…');
    try {
      const respuesta = await pedirJSON(API.reserva, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify(datosReserva(formulario)),
      });
      mostrarExito(alertaExito, $('#reserva-exito-texto'), $('#reserva-exito-codigo'), respuesta);
      formulario.reset();
      fecha.min = hoyISO();
      if (avisoEspecialidad) avisoEspecialidad.hidden = true;
    } catch (error) {
      mostrarErrorEnvio(alertaError, $('#reserva-error-texto'), error.message);
    } finally {
      bloquearBoton(boton, false);
    }
  });

  formulario.addEventListener('input', (evento) => limpiarErrorSiAplica(evento.target));
  formulario.addEventListener('change', (evento) => limpiarErrorSiAplica(evento.target));
}

/* ============================================================
 * 5. Formulario de candidatura (empleo)
 * ============================================================ */

function validarEmpleo(formulario) {
  const errores = [];
  const agregar = (campo, mensaje) => {
    const bloque = campo.closest('.field-group, .field');
    if (bloque && mensaje) errores.push({ bloque, campo, mensaje });
  };

  ['nombre', 'apellidos', 'poblacion', 'telefono', 'email'].forEach((nombre) => {
    const campo = formulario.elements[nombre];
    agregar(campo, mensajeDeValidez(campo));
  });

  // Al menos un puesto de interés.
  const puestos = $$('input[name="puestos"]', formulario);
  if (!puestos.some((puesto) => puesto.checked)) {
    agregar(puestos[0], 'Marca al menos un puesto de interés.');
  }

  // Currículum: obligatorio, extensión permitida y tamaño máximo.
  const cv = formulario.elements.curriculum;
  const archivo = cv.files && cv.files[0];
  let mensajeCv = '';
  if (!archivo) {
    mensajeCv = 'Adjunta tu currículum en PDF, DOC o DOCX.';
  } else {
    const extension = archivo.name.includes('.') ? archivo.name.split('.').pop().toLowerCase() : '';
    if (!EXTENSIONES_CV.includes(extension)) {
      mensajeCv = 'El currículum debe ser un archivo PDF, DOC o DOCX.';
    } else if (archivo.size === 0) {
      mensajeCv = 'El archivo está vacío. Elige otro.';
    } else if (archivo.size > MAX_CV_BYTES) {
      mensajeCv = `El archivo pesa ${(archivo.size / (1024 * 1024)).toFixed(1)} MB y el máximo es 5 MB.`;
    }
  }
  agregar(cv, mensajeCv);

  // Enlace profesional: opcional, pero si se escribe debe ser una URL http(s).
  const perfil = formulario.elements.perfil_url;
  if (perfil.value.trim() !== '') {
    let mensajePerfil = mensajeDeValidez(perfil);
    if (!mensajePerfil && !/^https?:\/\//i.test(perfil.value.trim())) {
      mensajePerfil = 'Escribe una dirección completa que empiece por https://';
    }
    agregar(perfil, mensajePerfil);
  }

  // Privacidad.
  const privacidad = formulario.elements.privacidad;
  if (!privacidad.checked) {
    agregar(privacidad, 'Debes aceptar la política de privacidad para enviar tu candidatura.');
  }

  return errores;
}

function initEmpleo() {
  const formulario = $('#form-empleo');
  if (!formulario) return;

  const alertaExito = $('#empleo-exito');
  const alertaError = $('#empleo-error');
  const avisos = $('#empleo-avisos');

  formulario.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    limpiarErrores(formulario);
    if (avisos) avisos.textContent = '';
    ocultarAlerta(alertaExito);
    ocultarAlerta(alertaError);

    const errores = validarEmpleo(formulario);
    if (errores.length > 0) {
      mostrarErrores(errores, avisos);
      return;
    }

    const boton = $('button[type="submit"]', formulario);
    bloquearBoton(boton, true, 'Enviando…');
    try {
      // FormData viaja como multipart/form-data (necesario para adjuntar el CV).
      // El navegador pone solo la cabecera Content-Type con su boundary.
      const respuesta = await pedirJSON(API.empleo, {
        method: 'POST',
        headers: { Accept: 'application/json' },
        body: new FormData(formulario),
      });
      mostrarExito(alertaExito, $('#empleo-exito-texto'), null, respuesta);
      formulario.reset();
    } catch (error) {
      mostrarErrorEnvio(alertaError, $('#empleo-error-texto'), error.message);
    } finally {
      bloquearBoton(boton, false);
    }
  });

  formulario.addEventListener('input', (evento) => limpiarErrorSiAplica(evento.target));
  formulario.addEventListener('change', (evento) => limpiarErrorSiAplica(evento.target));
}

/* ============================================================
 * Arranque
 * ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  initMenu();
  initDesplegables();
  initPanelContacto();
  initReserva();
  initEmpleo();
});
