const fs = require('fs');
const d = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  WidthType, AlignmentType, ShadingType, BorderStyle, HeadingLevel,
  PageOrientation, VerticalAlign } = d;

const FONT = 'Calibri';
const GRAY_HEAD = 'D9D9D9';
const FILL = '808080';
const border = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
const borders = { top: border, bottom: border, left: border, right: border };
const cellMargins = { top: 30, bottom: 30, left: 100, right: 100 };

const p = (runs, opts = {}) => new Paragraph({ children: runs, ...opts });
const t = (text, o = {}) => new TextRun({ text, ...o });
const field = (label, value) =>
  p([t(label, { bold: true }), t(' ' + value)]);
const h2 = (text) => p([t(text)], { heading: HeadingLevel.HEADING_2 });
const h3 = (text) => p([t(text)], { heading: HeadingLevel.HEADING_3 });
const body = (text) => p([t(text)]);

// Costs table
const costRows = [
  ['Plataforma pública', '43,000', true],
  ['Diseño de nueva identidad gráfica del sitio web', '16,000'],
  ['Configuración base de vistas web de sitio público', '17,000'],
  ['Interactividad web y fichas intermedias', '7,000'],
  ['Modificación de versión 1 para compatibilidad', '3,000'],
  ['Base de datos', '17,000', true],
  ['Exportaciones a Excel', '12,000'],
  ['Cálculo de indicadores y ponderaciones', '5,000'],
  ['Diseño de visualizaciones de población', '20,000', true],
  ['Diseño de visualizaciones de población', '20,000'],
  ['Subtotal', '80,000', true],
  ['IVA (16 %)', '12,800'],
  ['Total', '92,800', true],
];
const CW = [6960, 2400];
const cell = (text, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders, margins: cellMargins,
  verticalAlign: VerticalAlign.CENTER,
  shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: 'auto' }
    : undefined,
  columnSpan: o.colSpan, rowSpan: o.rowSpan,
  children: [p(text ? [t(text, { bold: o.bold, size: o.size })] : [],
    { alignment: o.align, keepNext: o.keep,
      spacing: { before: 0, after: 0, line: 240 } })],
});
const costTable = new Table({
  width: { size: 9360, type: WidthType.DXA }, columnWidths: CW,
  rows: [
    new TableRow({ tableHeader: true, children: [
      cell('Módulos', CW[0], { bold: true, fill: GRAY_HEAD }),
      cell('Costo (MXN)', CW[1],
        { bold: true, fill: GRAY_HEAD, align: AlignmentType.RIGHT }),
    ] }),
    ...costRows.map(([a, b, bold]) => new TableRow({ children: [
      cell(a, CW[0], { bold }),
      cell(b, CW[1], { bold, align: AlignmentType.RIGHT }),
    ] })),
  ],
});

// Schedule table (landscape content width 12960)
const ACT_W = 4325, WK_W = 785;
const SCH_W = [ACT_W, ...Array(11).fill(WK_W)];
const C = AlignmentType.CENTER;
const S = 18;
const sched = [
  ['Plataforma pública', null],
  ['Diseño de nueva identidad gráfica del sitio web', [0, 1, 2]],
  ['Configuración base de vistas web de sitio público', [5, 6, 7, 8]],
  ['Interactividad web y fichas intermedias', [7, 8, 9, 10]],
  ['Modificación de versión 1 para compatibilidad', [1, 2]],
  ['Base de datos', null],
  ['Exportaciones a Excel', [6, 7]],
  ['Cálculo de indicadores y ponderaciones', [2, 3, 4]],
  ['Diseño de visualizaciones de población', null],
  ['Diseño de visualizaciones de población', [6, 7, 8, 9, 10]],
];
const head = { bold: true, fill: GRAY_HEAD, align: C };
const weeks = [1, 2, 3, 4, 5, 1, 2, 3, 4, 1, 2];
const schedTable = new Table({
  width: { size: 12960, type: WidthType.DXA }, columnWidths: SCH_W,
  rows: [
    new TableRow({ tableHeader: true, children: [
      cell('Actividad', ACT_W, { ...head, align: undefined, rowSpan: 2 }),
      cell('Octubre', WK_W * 5, { ...head, colSpan: 5 }),
      cell('Noviembre', WK_W * 4, { ...head, colSpan: 4 }),
      cell('Diciembre', WK_W * 2, { ...head, colSpan: 2 }),
    ] }),
    new TableRow({ tableHeader: true, children: weeks.map((n) =>
      cell(`Sem. ${n}`, WK_W, { ...head, size: S })) }),
    ...sched.map(([name, on]) => new TableRow({ children: [
      cell(name, ACT_W, on ? {} : { bold: true, fill: 'F2F2F2' }),
      ...weeks.map((_, i) => cell('', WK_W,
        { fill: !on ? 'F2F2F2' : on.includes(i) ? FILL : undefined })),
    ] })),
  ],
});

const portrait = [
  p([t('Cotización')], { heading: HeadingLevel.TITLE }),
  p([t('Servicio de actualización de plataforma ONIGIES.',
    { bold: true, size: 28 })], { spacing: { after: 240 } }),
  field('Fecha:', 'Ciudad de México, 2 de octubre de 2026'),
  field('Núm. de folio:', 'ONIGIES-2026-01'),
  p([t('Rubén Hernández'),
    new TextRun({ text: 'Dirección de Políticas de Igualdad y No Discriminación', break: 1 }),
    new TextRun({ text: 'Coordinación para la Igualdad de Género de la UNAM', break: 1 }),
    new TextRun({ text: 'Presente', break: 1 })], { spacing: { before: 240 } }),
  h2('Datos de quien cotiza'),
  field('Denominación o razón social:', 'Ricardo Sanginés Contreras, persona física (Régimen Simplificado de Confianza)'),
  field('Nombre de quien cotiza:', 'Ricardo Sanginés Contreras'),
  field('Cargo de quien cotiza:', 'Consultor en desarrollo de plataformas'),
  h2('Descripción del bien o servicio'),
  p([t('Concepto: ', { bold: true }),
    t('Servicio de actualización de plataforma ONIGIES.')]),
  body('El Observatorio Nacional para la Igualdad de Género en las Instituciones de Educación Superior (ONIGIES) renueva su plataforma para registrar, validar y dar a conocer los resultados de las instituciones de educación superior (IES) conforme a la nueva metodología. El servicio comprende los módulos y actividades siguientes, calendarizados en el cronograma anexo:'),
  h3('Diseño de nueva identidad gráfica del sitio web'),
  body('El sitio web tendrá un nuevo diseño para presentar la información y para contar de mejor manera la narrativa del objetivo, la metodología y los resultados.'),
  h3('Configuración base de vistas web de sitio público'),
  body('Vista inicio: resumen de los derechos, explicación metodológica, vista histórica y descarga de datos concentrados.'),
  body('Vista por IES: cada una de las IES con datos aprobados tendrá una página donde se mostrarán los resultados del último año, así como un resumen del avance histórico. Además, se podrán descargar los datos de origen.'),
  h3('Interactividad web y fichas intermedias'),
  body('Se intentará agregarle mayor interactividad y animaciones a las visualizaciones, para hacerlas visualmente atractivas y llamativas. La interactividad (ya sea por medio del mouse o con clics) incluirá fichas o tarjetas preliminares de resumen que permitan a las personas usuarias permanecer en la misma vista.'),
  h3('Modificación de versión 1 para compatibilidad'),
  body('La versión anterior se modificará para que siga accesible en un subdominio o una ruta URL específica, que distinga la versión previa de la nueva.'),
  h3('Exportaciones a Excel'),
  body('Las IES podrán descargar su información en cualquier momento del registro, mientras que el público general podrá descargarla una vez que haya sido aprobada.'),
  h3('Cálculo de indicadores y ponderaciones'),
  body('La plataforma calculará los niveles de avance de los observables y sus ponderaciones, conforme a la nueva metodología.'),
  h3('Diseño de visualizaciones de población'),
  body('Se desarrollarán visualizaciones específicas para mostrar las diferencias de sexo-género de las poblaciones de los sectores y subsectores.'),
  h2('Costos y condiciones'),
  field('Costo antes de IVA:', '$80,000.00 MXN'),
  field('Costo después de IVA:', '$92,800.00 MXN'),
  field('Tipo de moneda:', 'pesos mexicanos (MXN)'),
  field('Tiempo de entrega:', 'del 1 de octubre al 31 de diciembre de 2026, conforme al cronograma anexo.'),
  field('Lugar de entrega:', 'en línea, en la plataforma onigies.unam.mx y en la infraestructura que indique la CIGU.'),
  field('Vigencia:', '30 días naturales a partir de la fecha de la presente cotización.'),
  field('Garantías:', 'corrección sin costo de los defectos de lo entregado, durante los tres meses posteriores a la última entrega.'),
  p([t('Firma de quien cotiza', { bold: true })],
    { spacing: { before: 360 }, keepNext: true }),
  p([t('______________________________')],
    { spacing: { before: 1200, after: 60 }, keepNext: true }),
  p([t('Ricardo Sanginés Contreras')],
    { spacing: { after: 0 }, keepNext: true }),
  p([t('Consultor en desarrollo de plataformas')]),
];

const landscape = [
  h2('Anexo. Cronograma de actividades, octubre a diciembre de 2026'),
  body('Módulos y actividades en el orden del cuadro de conceptos entregado a la Titular; semanas de trabajo sombreadas. La entrega final está prevista para la segunda semana de diciembre.'),
  schedTable,
];

const margin = { top: 1440, right: 1440, bottom: 1440, left: 1440 };
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 22 },
      paragraph: { spacing: { after: 120, line: 264 } } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal',
        run: { font: FONT, size: 40, bold: true, color: '1F1F1F' },
        paragraph: { spacing: { after: 60 } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal',
        quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: '1F3864' },
        paragraph: { spacing: { before: 360, after: 120 }, keepNext: true,
          outlineLevel: 1,
          border: { bottom: { style: BorderStyle.SINGLE, size: 4,
            color: 'BFBFBF', space: 2 } } } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal',
        quickFormat: true,
        run: { font: FONT, size: 22, bold: true, color: '1F3864' },
        paragraph: { spacing: { before: 240, after: 60 }, keepNext: true,
          outlineLevel: 2 } },
    ],
  },
  sections: [
    { properties: { page: { size: { width: 12240, height: 15840 }, margin } },
      children: portrait },
    { properties: { page: { size: { width: 12240, height: 15840,
        orientation: PageOrientation.LANDSCAPE }, margin } },
      children: landscape },
  ],
});
Packer.toBuffer(doc).then((b) => fs.writeFileSync(process.argv[2], b));
