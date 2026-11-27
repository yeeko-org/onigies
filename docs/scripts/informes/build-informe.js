// Builds an activity report .docx from its record: the text after the
// record's body separator is the single source, so md and docx can't drift.
// Usage: node build-informe.js <record.md> <out.docx>
const fs = require('fs');
const d = require('docx');
const { Document, Packer, Paragraph, TextRun, AlignmentType, HeadingLevel,
  LevelFormat, PageBreak } = d;

const FONT = 'Calibri';
const [, , src, out] = process.argv;
const raw = fs.readFileSync(src, 'utf8');
// frontmatter is parts[1], record intro parts[2], letter + report parts[3]
const text = raw.split(/^---$/m).slice(3).join('---').trim();

const t = (s, o = {}) => new TextRun({ text: s, ...o });
const runsWithBreaks = (lines, o = {}) => lines.map((l, i) =>
  t(l.replace(/^\*\*|\*\*$/g, ''), { ...o, break: i ? 1 : 0 }));

const children = [];
const blocks = text.split(/\n\s*\n/);
for (const block of blocks) {
  const lines = block.split('\n').map((l) => l.replace(/\\$/, '').trim());
  const first = lines[0];
  if (/^\*\*INFORME/.test(first)) {
    children.push(new Paragraph({ children: [new PageBreak()] }));
    children.push(new Paragraph({ alignment: AlignmentType.CENTER,
      spacing: { after: 360 },
      children: runsWithBreaks(lines, { bold: true, size: 26 }) }));
  } else if (/^\*\*.*\*\*$/.test(first) && lines.length === 1) {
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_3,
      children: [t(first.slice(2, -2))] }));
  } else if (/^- /.test(first)) {
    for (const l of lines) children.push(new Paragraph({
      numbering: { reference: 'bullets', level: 0 },
      children: [t(l.slice(2))] }));
  } else if (/^\d+\. /.test(first)) {
    for (const l of lines) children.push(new Paragraph({
      numbering: { reference: 'numbers', level: 0 },
      children: [t(l.replace(/^\d+\. /, ''))] }));
  } else if (/^Ciudad de México/.test(first)) {
    children.push(new Paragraph({ alignment: AlignmentType.RIGHT,
      spacing: { after: 480 }, children: [t(first)] }));
  } else if (first === 'Atentamente.') {
    children.push(new Paragraph({ spacing: { before: 360, after: 1200 },
      children: [t(first)] }));
  } else {
    const after = lines.length > 1 ? 360 : 240;
    children.push(new Paragraph({ spacing: { after },
      alignment: lines.length > 1 ? undefined : AlignmentType.JUSTIFIED,
      children: runsWithBreaks(lines) }));
  }
}

const listLevel = (format, textFmt) => [{ level: 0, format, text: textFmt,
  alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720, hanging: 360 } } } }];
const margin = { top: 1440, right: 1440, bottom: 1440, left: 1440 };
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: 22 },
      paragraph: { spacing: { after: 120, line: 264 } } } },
    paragraphStyles: [
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal',
        quickFormat: true,
        run: { font: FONT, size: 22, bold: true, color: '1F3864' },
        paragraph: { spacing: { before: 240, after: 60 }, keepNext: true,
          outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: 'bullets', levels: listLevel(LevelFormat.BULLET, '•') },
    { reference: 'numbers', levels: listLevel(LevelFormat.DECIMAL, '%1.') },
  ] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 },
    margin } }, children }],
});
Packer.toBuffer(doc).then((b) => fs.writeFileSync(out, b));
