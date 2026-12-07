/* Language (EN/ES) and theme (dark/light) toggles.
   English text lives in the HTML; Spanish text lives in ES below, keyed by data-i18n. */
(function () {
  var ES = {
    skip: 'Ir a los proyectos', brand_role: '/ANALISTA DE DATOS',
    nav_work: 'Proyectos', nav_about: 'Sobre mí', nav_experience: 'Experiencia', nav_email: 'Email', nav_contact: 'Contacto',
    role: 'Analista de Datos Senior', city: 'Madrid', langs: 'Español e inglés',
    hero_title: 'Encuentro el <span class="sel">número</span><br>que cambia la decisión.',
    hero_lede: 'Ocho años de analítica en banca, seguros y trading, casi siempre al lado de equipos de ventas y marketing. En IG Group fui responsable de los datos y el testing de un rediseño de rebates que redujo su coste un 10% y aumentó el alcance de clientes un 25–30%, antes de desplegarse en todos los mercados.',
    cta_cv: 'Descargar CV', cta_work: 'Ver los casos de estudio',
    career_h: 'Mi carrera, en un gráfico', career_note: '2019 → hoy',
    lane_place: 'vivo en', lane_work: 'trabajo', lane_study: 'estudios',
    tl_bbva: 'Modelos de propensión para ~900K clientes · ventas un 18% sobre objetivo',
    tl_nn: 'Segmentación por CLV · 60+ horas al mes de reporting automatizadas',
    tl_ig: 'Rediseño de rebates: −10% de coste, +25–30% de alcance',
    tl_now: 'ahora',
    work_h: 'Casos de estudio',
    work_intro: 'Preguntas de negocio en las que he trabajado de verdad, reconstruidas de principio a fin con datos sintéticos: modelo SQL, controles de calidad, análisis, dashboard y una recomendación. Sin datos de ningún empleador, y cada cifra es reproducible.',
    read_case: 'Leer el caso', in_progress: 'En curso',
    sec_trading: 'Trading · bróker online', sec_ins: 'Seguros · renovaciones', sec_retail: 'Retail · e-commerce',
    c2_title: 'Crecimiento y retención de clientes',
    c2_tag: 'Un dashboard interactivo de clientes para un bróker online, y un modelo que indica al equipo a quién llamar primero.',
    c2_stat: 'del ingreso en riesgo alcanzado con el 20% de las llamadas',
    c2_stat2: 'del gasto en marketing de 2023–24 fue a afiliados, que aportaron el 20% de los clientes con fondos',
    ax_calls: 'clientes llamados →', k_model: 'modelo', k_rule: 'regla simple', k_random: 'aleatorio', t_ab: 'Test A/B',
    c3_title: 'Retención de asegurados y distribución',
    c3_tag: 'Qué asegurados están a punto de irse y a cuáles una llamada puede retener de verdad.',
    c3_stat: 'de bajas con subidas del 12–20%, frente al 13% con 3–7%',
    c3_stat2: 'de valor neto con la mitad de llamadas de retención',
    c1_title: 'Inteligencia de clientes',
    c1_tag: 'Quién merece la pena retener, quién se está yendo en silencio y qué canal trae a los buenos.',
    c1_stat: 'del margen bruto viene del 20% de clientes con más valor',
    c1_stat2: 'margen a 24 meses de clientes por referidos frente a redes sociales de pago',
    ax_customers: 'clientes →', t_seg: 'Segmentación',
    about_h: 'Cómo trabajo',
    about_p: 'Empecé en la Oficina del CEO de un banco en Lima, después me mudé a Madrid y pasé a seguros y trading. Lo constante: trabajo cerca de quienes venden, y mi trabajo es que su próxima decisión sea más fácil y esté mejor informada.',
    r1_t: 'Empezar por la decisión, no por el dataset.', r1_d: '¿Quién va a actuar con esto y qué le haría actuar distinto? Eso decide la métrica, el corte y el gráfico.',
    r2_t: 'Nada es cierto hasta que cuadra.', r2_d: 'Recuentos, totales y casos límite se comprueban antes de que un insight salga de mi portátil, y los supuestos quedan escritos donde todos los vean.',
    r3_t: 'Automatizar la parte aburrida.', r3_d: 'Los informes semanales se convierten en pipelines, para dedicar el tiempo al criterio y a la conversación con el equipo.',
    toolbox: 'Herramientas de cada día',
    exp_h: 'Experiencia', exp_intro: 'Banca, seguros y trading, en España, Perú y más de 11 mercados europeos.',
    ig_flag: 'Rol clave', r_ig: 'Analista de Datos, Operaciones de Ventas',
    t_ig: 'Punto de contacto de datos e insights para Ventas en la División EU, dando soporte a 6 Office Heads y al Director Comercial en más de 11 mercados europeos.',
    ig_list: '<li><b>Rediseño de rebates.</b> Construí el dashboard en Python y la estructura de datos de un test multipaís de un nuevo esquema de rebates. El coste de rebates bajó un 10% y el alcance de clientes creció un 25–30% en los mercados del test, y el esquema se desplegó en todos los mercados.</li><li><b>Revisión semanal del negocio.</b> Automaticé en Python un scorecard para el WBR que reúne KPIs de ventas, actividad, engagement, SLAs, NPS y adopción del chat con IA desde GCP, Oracle y Salesforce en una vista semana a semana para unos 30 managers.</li><li><b>Analítica de llamadas a clientes.</b> Construí modelos de scoring, pipelines y reporting semanal en BigQuery para Alemania, Italia y Suecia. Los clientes contactados alcanzaron el estatus de alto valor un 20% más rápido, y los KPIs de llamadas de 6 oficinas se rebalancearon según resultados, no volumen.</li><li><b>Spread pricing.</b> Fui responsable de los datos de un modelo que ajustaba los spreads según demanda y volatilidad, midiendo el trading dentro y fuera del horario de mercado frente a un grupo de control.</li>',
    r_nn: 'Analista de Datos, Marketing',
    t_nn: 'Data translator entre Marketing y Data Science: responsable de la estrategia de segmentación basada en CLV, desplegué el modelo de CLV dentro del modelo de siguiente producto y automaticé el reporting en Power BI, ahorrando más de 60 horas al mes.',
    r_bbva: 'Manager de Sinergia de Ventas, Oficina del CEO · Business Analyst',
    t_bbva: 'Construí modelos de propensión y de potencial de negocio para más de 20.000 clientes corporativos y ~900K clientes de nómina, ayudando a los equipos comerciales a superar sus objetivos anuales en un 18%. Después diseñé modelos de trabajo entre banca minorista y corporativa en la Oficina del CEO.',
    d_amazon: 'Desde nov 2026', r_amazon: 'Data Analyst Senior, Fleet Planning',
    d_edu: 'Formación', t_edu: 'MBA, Pacífico Business School (Lima) · Licenciatura en Administración de Empresas, Universidad de Piura.',
    contact_label: 'Contacto', contact_h: '¿Tienes una pregunta que tus datos deberían estar respondiendo?',
    colophon: 'Colores: Tokyo Night · Tipografía: Geist · Datos: sintéticos',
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
    dl_ins_0: "Una fila por asegurado: año de nacimiento, región, canal, primera póliza",
    dl_ins_1: "Una fila por póliza: producto, canal, cobertura, forma de pago",
    dl_ins_2: "Una fila por anualidad: prima, oferta de renovación, resultado",
    dl_ins_3: "Siniestros: estado, importe pagado, días hasta cierre",
    dl_ins_4: "Piloto aleatorizado de llamadas de retención: grupo y si se contactó",
    dl_e: "↓  Descarga los datos",
    dl_h: "Llévate los datos y pruébalo tú.",
    dl_p: "Todas las tablas brutas de este caso, en CSV, con el README y el diccionario de datos. Son sintéticas, creadas con un script con semilla fija, así que puedes reproducir mis cifras o encontrar las tuyas. Los problemas de calidad de datos que planté siguen ahí.",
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
      a.setAttribute('href', a.getAttribute('href').replace(/CV-(EN|ES)\.pdf$/, 'CV-' + lang.toUpperCase() + '.pdf'));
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
