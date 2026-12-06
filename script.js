/* Language (EN/ES) and theme (dark/light) toggles.
   English text lives in the HTML; Spanish text lives in ES below, keyed by data-i18n. */
(function () {
  var ES = {
    brand_role: '/ANALISTA DE DATOS',
    nav_work: 'Proyectos', nav_approach: 'Enfoque', nav_experience: 'Experiencia', nav_contact: 'Contacto',
    hero_eyebrow: 'ANALISTA DE DATOS SENIOR · ANALÍTICA COMERCIAL, VENTAS Y MARKETING',
    hero_title: 'Convierto datos complejos<br>en <span class="accent">decisiones claras.</span>',
    hero_lede: 'Soy Gonzalo, analista de datos con 8 años de experiencia en banca, seguros, trading y logística. Conecto datos de clientes, comerciales y operativos para que los equipos entiendan qué está pasando y decidan qué hacer después.',
    cta_cv: 'Descargar CV', cta_work: 'Ver proyectos',
    hero_location: 'MADRID, ESPAÑA · ES / EN',
    visual_head: 'SEÑALES DE RENDIMIENTO', visual_live: 'VISTA ANALÍTICA',
    visual_a: 'Actividad de clientes', visual_b: 'Tendencia comercial', illustrative: 'ILUSTRATIVO',
    note_title: 'De la señal a la acción', note_sub: 'Insights pensados para decidir',
    hero_index: 'INTRODUCCIÓN',
    strip_label: 'ÁREAS DE FOCO', strip_1: 'Inteligencia de clientes', strip_2: 'Rendimiento comercial', strip_3: 'BI orientado a decisiones', strip_4: 'Automatización analítica',
    work_eyebrow: '01 / PROYECTOS',
    work_title: 'Análisis construidos sobre<br><span class="muted">preguntas de negocio reales.</span>',
    work_intro: 'Una colección creciente de casos de estudio de principio a fin con datos públicos o sintéticos. Cada proyecto une una pregunta de negocio clara con métodos transparentes, resultados útiles y próximos pasos prácticos.',
    art_core: 'Señales de<br>clientes', chip_1: 'VALOR', chip_2: 'RETENCIÓN', chip_3: 'CRECIMIENTO', art_caption: 'DATOS PÚBLICOS / SINTÉTICOS',
    flagship: 'PROYECTO PRINCIPAL', in_dev: 'EN DESARROLLO',
    p1_title: 'Plataforma de<br>Inteligencia de Clientes',
    p1_desc: 'Un flujo analítico práctico para entender el valor de cada cliente, identificar señales de retención y detectar oportunidades de crecimiento, con datos sintéticos claramente etiquetados.',
    tag_seg: 'SEGMENTACIÓN', p1_link: 'Leer el brief del proyecto',
    p2_caption: 'ILUSTRATIVO · DATOS PÚBLICOS', planned: 'PROYECTO PLANIFICADO',
    p2_title: 'Rendimiento de Ventas<br>y Analítica de Ingresos',
    p2_desc: 'Analizar tendencias, mix y palancas de rendimiento en un análisis transparente y reproducible.',
    p3_caption: 'CALIDAD DE DATOS · MODELADO · MÉTRICAS',
    p3_title: 'Modelo de Datos<br>Listo para Analítica',
    p3_desc: 'Construir una capa de transformación SQL ordenada, con métricas documentadas y controles de calidad.',
    tag_model: 'MODELADO DE DATOS',
    approach_eyebrow: '02 / CÓMO TRABAJO',
    approach_title: 'Un buen análisis<br>hace <span class="accent">avanzar.</span>',
    approach_copy: 'Empiezo por la decisión que alguien necesita tomar y construyo un camino fiable desde los datos de origen hasta una recomendación clara. Automatizo el trabajo mecánico para dedicar mi tiempo a las decisiones de criterio.',
    approach_link: 'Ver la experiencia que lo respalda',
    s1_t: 'Plantear la pregunta', s1_d: 'Alinear el contexto de negocio, la audiencia y la decisión que el análisis debe apoyar.',
    s2_t: 'Generar confianza en los datos', s2_d: 'Usar SQL y Python para preparar, validar y explorar los datos con supuestos explícitos.',
    s3_t: 'Hacer la respuesta útil', s3_d: 'Traducir hallazgos en dashboards enfocados, narrativa y próximos pasos prácticos.',
    exp_eyebrow: '03 / EXPERIENCIA',
    exp_title: 'Analítica con<br><span class="muted">contexto comercial.</span>',
    exp_intro: 'Ocho años en banca, seguros, trading y logística, la mayor parte integrado en equipos de ventas y marketing en España, Perú y más de 11 mercados europeos.',
    d_amazon: 'NOV 2026 – ACTUALIDAD', r_amazon: 'Data Analyst Senior · Fleet Planning',
    t_amazon: 'Valido más de 35 señales de demanda que alimentan la previsión de demanda, con controles automatizados que detectan anomalías y errores de datos antes de que lleguen a las previsiones a semanas y meses vista.',
    tools_amazon: 'SQL / PYTHON / PREVISIÓN DE DEMANDA',
    d_ig: 'ENE 2026 – NOV 2026', r_ig: 'Analista de Datos · Operaciones de Ventas',
    t_ig: 'Responsable de los datos y el testing de un rediseño multipaís de rebates que redujo su coste un 10% y aumentó el alcance de clientes un 25–30% en los mercados del test, antes de desplegarse en todos. Automaticé un scorecard semanal (WBR) usado por unos 30 managers y di soporte a 6 Office Heads en más de 11 mercados europeos.',
    d_nn: 'SEP 2023 – ENE 2026', r_nn: 'Analista de Datos · Marketing',
    t_nn: 'Data translator entre Marketing y Data Science: responsable de la estrategia de segmentación basada en CLV, desplegué el modelo de CLV dentro del modelo de siguiente producto y automaticé el reporting en Power BI, ahorrando más de 60 horas al mes.',
    d_bbva: 'JUN 2019 – FEB 2023', r_bbva: 'Manager de Sinergia de Ventas, Oficina del CEO · Business Analyst',
    t_bbva: 'Construí modelos de propensión y de potencial de negocio para más de 20.000 clientes corporativos y ~900K clientes de nómina, ayudando a los equipos comerciales a superar sus objetivos anuales en un 18%. Después diseñé modelos de trabajo entre banca minorista y corporativa en la Oficina del CEO.',
    tools_bbva: 'MODELOS DE PROPENSIÓN / DASHBOARDS / BANCA',
    d_edu: 'FORMACIÓN', r_edu: 'MSc Big Data &amp; Analytics · MBA',
    t_edu: 'MSc en Big Data &amp; Analytics (Madrid, 2023–2024), MBA (Lima, 2021–2023) y Licenciatura en Administración de Empresas por la Universidad de Piura.',
    tools_edu: 'ESPAÑOL (NATIVO) / INGLÉS (FLUIDO)',
    contact_eyebrow: 'HABLEMOS', contact_title: '¿Tienes una pregunta de datos<br>que merezca respuesta?',
    gh_soon: 'proyectos próximamente', contact_cta: 'Iniciar una conversación',
    footer_built: 'HECHO CON CURIOSIDAD', back_top: 'VOLVER ARRIBA ↑',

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
    if (meta) meta.setAttribute('content', root.dataset.theme === 'light' ? '#f6f5f0' : '#0b0d12');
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

  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
