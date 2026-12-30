// Artifact Tool backend. framework_draft.py supplies the checked job on stdin.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const tools = path.join(process.env.SKILL_DIR, 'container_tools');
const { makeSpeakerNotesParagraphs, finalizePresentation } = await import(
  pathToFileURL(path.join(tools, 'artifact_tool_utils.mjs')).href
);
const { width, height, slides } = JSON.parse(fs.readFileSync(0, 'utf8'));
const workspaceDir = path.resolve(process.argv[2]);
const output = path.join(workspaceDir, 'out');
const fontPolicy = { basis: 'design', families: ['Times New Roman'] };
const pres = Presentation.create({ slideSize: { width, height } });
const manifest = [];
const zero = { style: 'solid', width: 0, fill: 'none' };

for (const { trial, canvas, draw, reference, crops, notes } of slides) {
  const slide = pres.slides.add();
  slide.background.fill = '#FFFFFF';
  const record = { no_title: true, images: [], labels: [], native: 0, charts: 0 };
  manifest.push(record);
  const dx = reference ? 1000 : 0, dy = (height - canvas) / 2;
  const pos = (x, y, w, h) => ({ left: dx + x, top: dy + y, width: w, height: h });
  let serial = 0;
  const shape = (geometry, position, fill, line = zero, extra = {}) => slide.shapes.add({
    name: `${trial} ${geometry} ${++serial}`, geometry, position, fill, line, ...extra,
  });
  function picture(file, position, name) {
    const blob = fs.readFileSync(file);
    record.images.push(createHash('sha256').update(blob).digest('hex'));
    const pic = slide.images.add({ blob, contentType: 'image/png', position, fit: 'contain' });
    pic.name = `${trial} ${name} ${++serial}`;
  }
  if (reference) {
    picture(reference.file, {
      left: 0, top: (height - reference.height) / 2, width: 1000, height: reference.height,
    }, 'source');
  }
  for (const row of draw) {
    const [op, x, y, u, v, col, size, bold] = row;
    if (op === 'i') {
      const crop = crops[col];
      const w = Math.min(u, v * crop.width / crop.height), h = w * crop.height / crop.width;
      picture(crop.file, pos(x + (u - w) / 2, y + (v - h) / 2, w, h), col);
      continue;
    }
    if (op === 't') {
      const box = shape('textbox', pos(x, y, u, v), 'none');
      box.text = col;
      box.text.style = {
        fontSize: (Math.round(size * 1.5) / 2) + 'pt', typeface: fontPolicy.families[0],
        wrap: 'none', verticalAlignment: 'middle', alignment: row[8] || 'center',
        insets: { left: 0, top: 0, bottom: 0, right: 0 }, color: '#151C21', bold: !!bold,
      };
      record.labels.push(col);
      continue;
    }
    record.native++;
    if (['box','oval','path'].includes(op)) {
      const style = size === 'none' || !bold ? zero : { style:'solid', width:bold, fill:size };
      if (op === 'path') {
        shape('custom', pos(x,y,u,v), col, style,
          {customPaths:[{width:u,height:v,commands:row[8]}]});
      } else {
        shape(op === 'box' ? 'rect' : 'ellipse', pos(x,y,u,v), col, style);
      }
    } else if (op === 'b') {
      shape('rect', pos(x, y, u, v), col || '#FFFFFF',
        { style: 'solid', width: 1.3, fill: size || '#68747B' });
    } else if (op === 'r') {
      shape('rect', pos(x, y, u, v), col || '#243F47');
    } else if (op === 'd') {
      shape('ellipse', pos(x - u, y - u, 2 * u, 2 * u), v || '#243F47');
    } else if (op === 'a' || op === 'l') {
      const arrow = op === 'a';
      const position = {
        ...pos(Math.min(x, u), Math.min(y, v), Math.abs(u - x), Math.abs(v - y)),
        horizontalFlip: x > u, verticalFlip: y > v,
      };
      shape('connector', position, 'none', {
        style: 'solid', width: arrow ? 2.2 : (size || 2), fill: arrow ? '#000000' : (col || '#000000'),
      }, { kind: 'straight', ...(arrow ? { tail: { type: 'triangle', width: 'med', length: 'med' } } : {}) });
    } else {
      throw Error(`${trial}: unsupported draw operation ${JSON.stringify(row)}`);
    }
  }
  slide.speakerNotes.text = makeSpeakerNotesParagraphs(notes);
}

fs.mkdirSync(output);
fs.writeFileSync(path.join(output, 'editability.json'), JSON.stringify(manifest, null, 2));
const finalPath = path.join(output, 'editable.pptx');
const candidatePath = path.join(workspaceDir, 'draft.pptx');
await (await PresentationFile.exportPptx(pres)).save(candidatePath);
if (process.env.FINAL === '1') {
  await finalizePresentation({
    workspaceDir, candidatePath, finalPath, pythonExecutable: process.env.PY,
    integrityValidatorPath: path.join(tools, 'inspect_presentation_package_integrity.py'),
    layoutValidatorPath: path.join(tools, 'inspect_presentation_layout_geometry.py'),
    layoutArgs: ['--expected-slide-size-emu', [width, height].map(x => Math.round(x * 9525)).join(','),
      '--cover-role', 'none'],
    requestedSlideCount: slides.length,
    coverOmissionRequestQuote: 'The figure is a standalone, title-free scientific illustration.',
    fontPolicy, verifyArtifactToolImport: true, receiptPath: path.join(workspaceDir, 'receipt.json'),
  });
} else {
  fs.renameSync(candidatePath, finalPath);
}
