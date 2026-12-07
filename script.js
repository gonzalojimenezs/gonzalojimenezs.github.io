/* Language (EN/ES) and theme (dark/light) toggles.
   English text lives in the HTML; Spanish text lives in ES below, keyed by data-i18n. */
(function () {
  var ES = {
    skip: 'Ir a los proyectos', brand_role: '/ANALISTA DE DATOS',
    nav_work: 'Proyectos', nav_about: 'Sobre mí', nav_experience: 'Experiencia', nav_email: 'Email', nav_contact: 'Contacto',
    role: 'Analista de Datos Senior', city: 'Madrid', langs: 'Español e inglés',
    hero_title: 'Encuentro el <span class="sel">número</span><br>que cambia la decisión.',
    hero_lede: 'Hola, soy Gonzalo. Llevo ocho años haciendo analítica en banca, seguros y trading, casi siempre sentado al lado de la gente de ventas y marketing. Por el camino he construido modelos que ayudaron a los equipos comerciales de BBVA a superar su objetivo en un 18%, he liberado más de 60 horas al mes de reporting en Nationale-Nederlanden y me encargué del testing de un rediseño de rebates en IG Group que bajó su coste un 10% y llegó a un 25–30% más de clientes.',
    cta_cv: 'Descarga mi CV', cta_ats: '¿Lo necesitas sencillo? Versión para ATS', cta_ats2: 'CV para ATS', cta_work: 'Enséñame los proyectos',
    career_h: 'Mi carrera, en un gráfico (cómo no)', career_note: '2016 → hoy',
    lane_place: 'vivo en', lane_work: 'trabajo', lane_study: 'estudios', lane_side: 'emprendí', tl_tarju: 'cofundador · flyers, trípticos, tarjetas y marketing', tl_ba: 'Adm. de Empresas',
    tl_bbva: 'Modelo de sinergias por referidos entre banca minorista y empresas · ventas un 18% sobre objetivo',
    tl_nn: 'Segmentación por CLV · Diseño y optimización de campañas · ML de Next Best Product',
    tl_ig: 'Rebates: −10% coste, +25–30% alcance · automatización · nuevos ingresos', pl_madrid: 'Madrid, España', pl_lima: 'Lima, Perú',
    tl_now: 'ahora',
    tl_santander: 'Prácticas · procesos bancarios menos dolorosos', tl_canvia: 'Prácticas · tarificación de servicios TI',
    work_h: 'Casos de estudio, o sea, la parte divertida',
    work_intro: 'Preguntas de negocio reales que he resuelto en el trabajo, reconstruidas desde cero con datos inventados para poder enseñártelas. Cada una llega hasta el final: SQL, controles de calidad, análisis, un dashboard para trastear y un «esto es lo que yo haría». Sin datos de ningún empleador, y puedes recalcular cada cifra tú mismo.',
    read_case: 'Échale un ojo', in_progress: 'En curso',
    sec_trading: 'Trading · bróker online', sec_ins: 'Seguros · renovaciones', sec_retail: 'Retail · e-commerce',
    c2_title: 'Crecimiento y retención de clientes',
    c2_tag: 'Un dashboard para curiosear entre los clientes de un bróker online, y un modelo que le dice al equipo a quién llamar primero (y quién puede esperar).',
    c2_stat: 'del ingreso en riesgo alcanzado con el 20% de las llamadas',
    c2_stat2: 'del gasto en marketing de 2023–24 fue a afiliados, que aportaron el 20% de los clientes con fondos',
    ax_calls: 'clientes llamados →', k_model: 'modelo', k_rule: 'regla simple', k_random: 'aleatorio', t_ab: 'Test A/B',
    c3_title: 'Retención de clientes y distribución',
    c3_tag: 'Qué clientes están a punto de irse y a cuáles una llamada a tiempo puede retener de verdad.',
    c3_stat: 'de bajas con subidas del 12–20%, frente al 13% con 3–7%',
    c3_stat2: 'de valor neto con la mitad de llamadas de retención',
    c1_title: 'Inteligencia de clientes',
    c1_tag: 'Quién merece la pena retener, quién se está yendo en silencio y qué canal trae a los buenos.',
    c1_stat: 'del margen bruto viene del 20% de clientes con más valor',
    c1_stat2: 'margen a 24 meses de clientes por referidos frente a redes sociales de pago',
    ax_customers: 'clientes →', t_seg: 'Segmentación',
    about_h: 'Cómo trabajo',
    about_p: 'Empecé en la Oficina del CEO de un banco en Lima y luego la cambié por Madrid, seguros y trading. Hay algo que no ha cambiado: me gusta estar cerca de quienes venden. Mi trabajo es que su próxima decisión sea más fácil y mucho menos a ojo.',
    r1_t: 'Empezar por la decisión, no por el dataset.', r1_d: '¿Quién va a actuar con esto y qué le haría hacer algo distinto? Responde a eso y la métrica, el corte y el gráfico casi se eligen solos.',
    r2_t: 'Nada es cierto hasta que cuadra.', r2_d: 'Recuentos, totales y casos raros se comprueban antes de que nada salga de mi portátil. Los supuestos quedan por escrito donde todos puedan verlos (y discutirlos).',
    r3_t: 'Automatizar lo aburrido.', r3_d: 'Si preparo el mismo informe cada lunes, está a punto de convertirse en un pipeline. Así queda tiempo para lo bueno: decidir con criterio y hablar de verdad con el equipo.',
    toolbox: 'Lo que hay en mi caja de herramientas',
    exp_h: 'Experiencia', exp_intro: 'Banca, seguros y trading, de Lima a Madrid y más de 11 mercados europeos.',
    ig_flag: 'Rol clave', r_ig: 'Analista de Datos, Operaciones de Ventas',
    t_ig: 'La persona de datos e insights de Ventas EU, trabajando con 6 Office Heads y el Director Comercial en más de 11 mercados europeos.',
    ig_list: '<li><b>Rediseño de rebates.</b> Construí el dashboard en Python y la fontanería de datos de un test multipaís de un nuevo esquema de rebates. El coste de rebates bajó un 10%, el alcance de clientes creció un 25–30% en los mercados del test y el esquema se lanzó en todos los mercados.</li><li><b>Revisión semanal del negocio.</b> Automaticé en Python un scorecard para el WBR que reúne KPIs de ventas, actividad, engagement, SLAs, NPS y adopción del chat con IA desde GCP, Oracle y Salesforce en una vista semana a semana para unos 30 managers. Adiós al copia-pega de los lunes.</li><li><b>Analítica de llamadas a clientes.</b> Construí modelos de scoring, pipelines y reporting semanal en BigQuery para Alemania, Italia y Suecia. Los clientes a los que llamamos alcanzaron el estatus de alto valor un 20% más rápido, y los KPIs de llamadas de 6 oficinas ahora premian resultados, no solo marcar números.</li><li><b>Spread pricing.</b> Fui responsable de los datos de un modelo que ajustaba los spreads según demanda y volatilidad, midiendo el trading dentro y fuera del horario de mercado frente a un grupo de control.</li>',
    r_nn: 'Analista de Datos, Marketing',
    t_nn: 'El traductor entre Marketing y Data Science, codo con codo con los equipos de Marketing y CRM.',
    nn_list: '<li><b>Segmentación por CLV.</b> Llevé la estrategia de segmentación basada en CLV: dejar tranquilos a los clientes de bajo potencial que ya aportan valor y contactar al resto en torno a sus hitos de valor esperado.</li><li><b>Modelo de siguiente producto.</b> Desplegué el modelo de CLV y lo conecté con el modelo de siguiente producto (qué necesita un cliente y cuándo), construido con Data Science a partir de señales transaccionales, demográficas y de momentos vitales.</li><li><b>Modelos para campañas.</b> Construí modelos en SQL y Python que puntúan el potencial de cada cliente por producto, afinando la segmentación y la conversión de las campañas en toda la cartera.</li><li><b>Reporting en piloto automático.</b> Automaticé los dashboards de Power BI, lo que le devolvió al equipo más de 60 horas al mes.</li>',
    r_bbva: 'Manager de Sinergia de Ventas, Oficina del CEO · Business Analyst',
    t_bbva: 'Cuatro años en Lima, primero en banca corporativa y después en la Oficina del CEO.',
    bbva_list: '<li><b>Sinergias minorista × empresas.</b> Mi trabajo más importante: el modelo de sinergias detrás de un sistema de referidos entre banca minorista y banca empresa y corporativa, para que cada lado le pasara al otro sus mejores leads y entrara más caja. Además, los dashboards de desempeño usados desde directores hasta el CEO.</li><li><b>A quién llamar primero.</b> Más de 20.000 clientes corporativos y un equipo de 20–25 personas: construí un modelo de propensión de contacto que sacaba los mejores clientes cada 30 días, afinado con el feedback de los gerentes comerciales.</li><li><b>Potencial de nómina.</b> Construí un modelo de potencial de negocio en tiempo real para ~900K clientes de nómina que ayudó a los comerciales a priorizar y superar sus objetivos anuales en un 18%.</li><li><b>Insights de retención.</b> Previsiones de captación y bajas de nóminas que mejoraron la retención de clientes un 6%.</li>',
    h_early: 'Donde empezó todo', r_early: 'Prácticas y un emprendimiento en Lima',
    t_early: '<b>Canvia</b> (2018–19): construí el modelo financiero de nuestros servicios de TI, previendo cuánto nos costaba cada uno y calculando cuánto cobrar, además de preparar la investigación para reuniones con clientes. <b>Tarju</b> (2017–19): cofundé una pequeña empresa que diseñaba y vendía flyers, trípticos, tarjetas de presentación y servicios de marketing. <b>Banco Santander Perú</b> (2016–17): mi curso intensivo sobre cómo funciona de verdad un banco, mapeando y mejorando procesos internos y construyendo la medición de riesgos del plan de continuidad de negocio.',
    d_amazon: 'Desde nov 2026', r_amazon: 'Data Analyst Senior, Fleet Planning',
    d_edu: 'Formación', t_edu: 'MBA, Pacífico Business School (Lima) · Licenciatura en Administración de Empresas, Universidad de Piura (Lima).',
    contact_label: 'Escríbeme', contact_h: '¿Tienes una pregunta que tus datos deberían estar respondiendo? Hablemos.',
    colophon: 'Colores: Tokyo Night · Tipografía: Geist · Datos: 100% inventados',
    back_top: 'Volver arriba ↑', footer_built: 'HECHO CON CURIOSIDAD',

    // data-download sections (case studies)
    dl_cus_0: "Una fila por cliente: fecha de alta, país, canal de captación, tramo de edad, fidelización",
    dl_cus_1: "Una fila por pedido: fecha, canal, descuento, estado",
    dl_cus_2: "Una fila por línea de pedido: producto, cantidad, precio unitario",
    dl_cus_3: "Catálogo: categoría, precio de lista, margen",
    dl_tra_0: "Una fila por cliente: registro, canal, país, KYC, primer depósito y primera operación",
    dl_tra_1: "Cliente × mes × clase de activo: operaciones, nocional, ingresos, P&L del cliente",
    dl_tra_2: "Depósitos y retiradas",
    dl_tra_3: "Gasto mensual por canal de captación",
    dl_tra_4: "Piloto de llamadas de retención: grupo y resultado",
    dl_tra_5: "Índice mensual de volatilidad de mercado",
    dl_ins_0: "Una fila por cliente: año de nacimiento, región, canal, primera póliza",
    dl_ins_1: "Una fila por póliza: producto, canal, cobertura, forma de pago",
    dl_ins_2: "Una fila por anualidad: prima, oferta de renovación, resultado",
    dl_ins_3: "Siniestros: estado, importe pagado, días hasta cierre",
    dl_ins_4: "Piloto aleatorizado de llamadas de retención: grupo y si se contactó",
    c4_title: 'El experimento del mes gratis', sec_ab: 'Fintech · experimento de precios',
    c4_tag: 'Las operaciones gratis atrajeron a más gente. ¿Se pagaron solas? Un test A/B, del plan a la decisión, con dos bugs cazados por el camino.',
    c4_stat: 'más registros fondearon con un primer mes gratis', c4_stat2: 'de ingreso por registro a 90 días. Lo gratis no sale gratis',
    c4_be: 'recuperación, día 66', ax_days: 'días desde el registro →', k_beg: 'principiantes', k_exp: 'expertos',
    dl_ab_0: "Una fila por registro: plataforma, versión de la app, país, canal, experiencia",
    dl_ab_1: "Asignación A/B del servidor (con los reintentos y reinstalaciones incluidos)",
    dl_ab_2: "Visitas a la pantalla de bienvenida registradas por la app: aquí se esconde el SRM",
    dl_ab_3: "Eventos del embudo: KYC, primer depósito, primera operación",
    dl_ab_4: "Usuario × día: operaciones, comisión, cambio de divisa",
    dl_e: "↓  Descarga los datos",
    dl_h: "Llévate los datos y juega tú.",
    dl_p: "Todas las tablas brutas de este caso, en CSV, con el README y el diccionario de datos. Todo lo inventa un script con semilla fija, así que puedes comprobar mis cifras o buscar las tuyas. Aviso: las trampas de calidad de datos que planté siguen ahí.",
    dl_btn: "Descargar todos los CSV",
    dl_rows: "filas",
    dl_card: "Datos CSV",

    pb_back: '← VOLVER A PROYECTOS', pb_eyebrow: 'PROYECTO PRINCIPAL / ANALÍTICA DE CLIENTES',
    pb_title: 'Plataforma de Inteligencia<br><span class="accent">de Clientes.</span>',
    pb_lede: 'Un ejemplo transparente y de principio a fin de cómo convertir la actividad de los clientes en decisiones prácticas sobre valor, retención y crecimiento.',
    pb_status: 'BRIEF DEL PROYECTO · ANÁLISIS EN CURSO', pb_data: 'SOLO DATOS PÚBLICOS / SINTÉTICOS',
    pb_glance: 'DE UN VISTAZO', pb_dt1: 'Área de negocio', pb_dd1: 'Analítica de clientes',
    pb_dt2: 'Preguntas', pb_dd2: 'Valor · retención · venta cruzada', pb_dt3: 'Herramientas previstas',
    pb_dt4: 'Política de datos', pb_dd4: 'Públicos o sintéticos', pb_dt5: 'Estado actual', pb_dd5: 'Alcance definido',
    pb_s1_e: '01 / LA PREGUNTA DE NEGOCIO', pb_s1_h: '¿Dónde debería enfocar un equipo su próxima acción con clientes?',
    pb_s1_p: 'Los equipos de clientes necesitan una visión consistente de quién aporta valor, qué actividad está cambiando y qué clientes podrían encajar con una siguiente oferta relevante. Este proyecto construirá un pequeño flujo analítico que haga esas preguntas medibles y explicables.',
    pb_callout: 'El proyecto muestra el patrón analítico. No representa resultados de Amazon, IG Group, Nationale-Nederlanden, BBVA ni de ningún otro empleador.',
    pb_s2_e: '02 / PREGUNTAS A RESPONDER',
    pb_s2_list: '<li>¿Cómo se distribuye el valor de los clientes en la cartera?</li><li>¿Qué grupos de clientes muestran patrones de engagement o valor realmente distintos?</li><li>¿Qué cambios de actividad pueden servir como señales de retención transparentes?</li><li>¿Qué segmentos podrían revisarse para una oportunidad relevante de venta cruzada o upselling?</li><li>¿Qué tan estables son las conclusiones al cambiar definiciones y ventanas temporales?</li>',
    pb_s3_e: '03 / FLUJO PROPUESTO',
    pb_s3_flow: '<div><b>01</b><strong>Definir</strong><span>Preguntas de negocio, granularidad, ventanas y reglas de KPIs</span></div><div><b>02</b><strong>Preparar</strong><span>Modelo SQL, diccionario de datos y controles de calidad</span></div><div><b>03</b><strong>Explorar</strong><span>Distribuciones, cohortes, segmentos y proxy de CLTV en Python</span></div><div><b>04</b><strong>Comunicar</strong><span>Informe orientado a decisiones, con limitaciones y próximos pasos</span></div>',
    pb_s4_e: '04 / DISEÑO ANALÍTICO', pb_s4_h: 'Métricas con definiciones que cualquiera puede revisar.',
    pb_s4_list: '<li><b>Valor del cliente:</b> ingresos o contribución observados en un periodo definido; el proxy de CLTV se separará claramente de una previsión.</li><li><b>Engagement:</b> recencia, frecuencia y tendencias de actividad adaptadas al dataset elegido.</li><li><b>Señal de retención:</b> un cambio de actividad basado en reglas, evaluado en un periodo posterior cuando los datos lo permitan.</li><li><b>Oportunidad:</b> encaje de segmento e indicadores de afinidad de producto, presentados como candidatos a revisar y no como decisiones automáticas.</li>',
    pb_s5_e: '05 / CONFIANZA Y VALIDACIÓN',
    pb_s5_p1: 'Antes de interpretar resultados, se revisan claves únicas, cobertura de fechas, valores ausentes, eventos duplicados, rangos de valores y la conciliación entre los totales de origen y del modelo. Se valida la estabilidad de los segmentos con distintos parámetros razonables. Si se añade un componente predictivo, se usará un holdout temporal y se comparará con una línea base simple, evitando fugas de actividad futura.',
    pb_s5_p2: 'Los resultados indicarán la cobertura del dataset y sus sesgos conocidos. Los datos sintéticos sirven para demostrar el flujo, pero no para demostrar impacto real en el negocio ni el rendimiento de un modelo.',
    pb_s6_e: '06 / ENTREGABLES PREVISTOS',
    pb_s6_list: '<li>README con fuente, licencia, instalación y diccionario de datos.</li><li>Transformaciones SQL para variables a nivel cliente y controles documentados.</li><li>Notebook o scripts de análisis en Python con pasos reproducibles.</li><li>Dashboard / informe centrado en valor del cliente, señales de retención y comparación de segmentos.</li><li>Caso de estudio con hallazgos, recomendaciones, supuestos y limitaciones.</li>',
    pb_s7_e: '07 / HITOS',
    pb_s7_list: '<li><span>Selección del dataset</span><em>Revisar la fuente pública y sus condiciones; si no, definir un generador sintético.</em></li><li><span>Diseño de métricas y esquema</span><em>Fijar granularidad, fechas, definiciones y reglas de calidad.</em></li><li><span>Capa de variables en SQL</span><em>Construir agregados por cliente y validar totales.</em></li><li><span>Exploración y evaluación</span><em>Perfilar distribuciones, segmentos y señales de retención.</em></li><li><span>Resultado listo para decidir</span><em>Construir el resumen visual y redactar recomendaciones basadas en evidencia.</em></li>',
    pb_s8_e: '08 / CRITERIOS DE ÉXITO',
    pb_s8_p: 'Un lector puede reproducir el análisis, entender cada métrica, ver cómo se comprobó la calidad, distinguir resultados observados de ilustrativos y explicar qué decisión apoya el trabajo. No se publicará ninguna cifra de impacto sin evidencia en los datos del proyecto.',
    pb_back_btn: 'Volver al portafolio'
  };
  var META = {
    en: { aria_lang: 'Cambiar a español', light: 'Switch to light mode', dark: 'Switch to dark mode' },
    es: { aria_lang: 'Switch to English', light: 'Cambiar a modo claro', dark: 'Cambiar a modo oscuro' }
  };

  // A page can add its own Spanish strings by defining window.I18N_ES = {key: '...'} before loading this script.
  if (window.I18N_ES) { for (var k in window.I18N_ES) ES[k] = window.I18N_ES[k]; }

  var root = document.documentElement;
  var nodes = document.querySelectorAll('[data-i18n]');
  nodes.forEach(function (el) { el.dataset.en = el.innerHTML; });
  var titleEn = document.title;
  var titleEs = titleEn.replace('Senior Data Analyst', 'Analista de Datos Senior')
                       .replace('Customer Intelligence Platform', 'Plataforma de Inteligencia de Clientes');

  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  function setLang(lang) {
    root.lang = lang;
    nodes.forEach(function (el) {
      var key = el.getAttribute('data-i18n');
      el.innerHTML = lang === 'es' && ES[key] ? ES[key] : el.dataset.en;
    });
    document.title = lang === 'es' ? titleEs : titleEn;
    document.querySelectorAll('[data-cv]').forEach(function (a) {
      a.setAttribute('href', a.getAttribute('href').replace(/CV-(EN|ES)(-ATS)?\.pdf/, 'CV-' + lang.toUpperCase() + '$2.pdf'));
    });
    document.querySelectorAll('[data-lang-toggle]').forEach(function (b) { b.setAttribute('aria-label', META[lang].aria_lang); });
    setThemeLabel();
  }

  function setThemeLabel() {
    var lang = root.lang === 'es' ? 'es' : 'en';
    var next = root.dataset.theme === 'light' ? 'dark' : 'light';
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) { b.setAttribute('aria-label', META[lang][next]); });
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', root.dataset.theme === 'light' ? '#e9e9ee' : '#1a1b26');
  }

  document.querySelectorAll('[data-lang-toggle]').forEach(function (b) {
    b.addEventListener('click', function () {
      var lang = root.lang === 'es' ? 'en' : 'es';
      store('lang', lang); setLang(lang);
    });
  });
  document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
    b.addEventListener('click', function () {
      root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
      store('theme', root.dataset.theme); setThemeLabel();
    });
  });

  if (!root.dataset.theme) root.dataset.theme = 'dark';
  setLang(root.lang === 'es' ? 'es' : 'en');

  // Local time in Madrid, shown in the hero
  var clocks = document.querySelectorAll('[data-clock]');
  function tick() {
    try {
      var t = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Madrid' }).format(new Date());
      clocks.forEach(function (c) { c.textContent = t; });
    } catch (e) {}
  }
  if (clocks.length) { tick(); setInterval(tick, 20000); }

  // On narrow screens the career chart scrolls: start at the most recent years
  document.querySelectorAll('.career-scroll').forEach(function (e) { e.scrollLeft = e.scrollWidth; });

  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
