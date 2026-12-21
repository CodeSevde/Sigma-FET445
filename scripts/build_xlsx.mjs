import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { FileBlob, SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const outputDir = path.join(root, "outputs", "seyma");
await fs.mkdir(outputDir, { recursive: true });

const workbook = Workbook.create({ defaultFont: "Arial" });
const summary = workbook.worksheets.add("Özet");
const detail = workbook.worksheets.add("Tüm Sonuçlar");

summary.showGridLines = false;
summary.getRange("A1:H1").merge();
summary.getRange("A1").values = [["Ekip öznitelik seçimi ve model karşılaştırması"]];
summary.getRange("A1:H1").format = {
  fill: "#000000",
  font: { name: "Arial", size: 16, bold: true, color: "#FFFFFF" },
  verticalAlignment: "center",
};
summary.getRange("A2:H2").merge();
summary.getRange("A2").values = [["Hazırlayan: Şeyma Nur Aydın (23040301070) | Birincil ölçüt: RMSLE"]];
summary.getRange("A2:H2").format = { font: { name: "Arial", size: 10, italic: true, color: "#404040" } };
summary.getRange("A4:H8").values = [
  ["Öznitelik yöntemi", "En başarılı model", "Özellik", "CV RMSLE ort.", "CV RMSLE ss", "Test RMSLE", "Test MAE", "Test R²"],
  ["Tüm öznitelikler", "Random Forest", 55, 0.9664, 0.0938, 1.2022, 209.01, 0.6686],
  ["Filtre (MI)", "Random Forest", 30, 0.9779, 0.0972, 1.1958, 190.51, 0.6721],
  ["Gömülü (Lasso)", "Random Forest", 39, 0.9687, 0.0927, 1.2251, 222.97, 0.6558],
  ["Sarmalayıcı (RFE)", "Random Forest", 25, 0.9521, 0.0919, 1.2012, 210.55, 0.6691],
];
summary.getRange("A4:H4").format = {
  fill: "#000000",
  font: { name: "Arial", size: 10, bold: true, color: "#FFFFFF" },
  horizontalAlignment: "center",
  verticalAlignment: "center",
  wrapText: true,
};
summary.getRange("A5:H8").format.font = { name: "Arial", size: 10 };
summary.getRange("C5:H8").format.horizontalAlignment = "right";
summary.getRange("D5:F8").format.numberFormat = "0.0000";
summary.getRange("G5:G8").format.numberFormat = "0.00";
summary.getRange("H5:H8").format.numberFormat = "0.0000";
summary.getRange("A5:H8").format.borders = { insideHorizontal: { style: "thin", color: "#D9E2F3" } };
summary.getRange("A6:H6").format.fill = "#E2F0D9";

summary.getRange("A10:H10").merge();
summary.getRange("A10").values = [["Temel bulgular"]];
summary.getRange("A10:H10").format = { fill: "#D9D9D9", font: { name: "Arial", size: 11, bold: true, color: "#000000" } };
summary.getRange("A11:H15").values = [
  ["Test döneminde en düşük RMSLE", "Filtre (MI) + Random Forest: 1,1958", "", "", "", "", "", ""],
  ["Çapraz doğrulamada en düşük RMSLE", "RFE + LightGBM: 0,9292 ± 0,0653", "", "", "", "", "", ""],
  ["RFE ile sadeleşme", "55 özellikten 25 özelliğe (%54,5 azalma)", "", "", "", "", "", ""],
  ["RFE + Random Forest süre etkisi", "35,47 sn'den 16,51 sn'ye (%53,5 azalma)", "", "", "", "", "", ""],
  ["Kukla modele göre test iyileşmesi", "Filtre + Random Forest ile yaklaşık %43,4", "", "", "", "", "", ""],
];
for (let r = 11; r <= 15; r++) summary.getRange(`B${r}:H${r}`).merge();
summary.getRange("A11:A15").format.font = { name: "Arial", size: 10, bold: true };
summary.getRange("B11:H15").format.font = { name: "Arial", size: 10 };
summary.getRange("A11:H15").format.borders = { insideHorizontal: { style: "thin", color: "#E7E6E6" } };
summary.getRange("A1:H15").format.verticalAlignment = "center";
summary.getRange("A1:H15").format.wrapText = true;
summary.getRange("A1:H15").format.autofitRows();
summary.getRange("A:A").format.columnWidth = 25;
summary.getRange("B:B").format.columnWidth = 30;
summary.getRange("C:C").format.columnWidth = 10;
summary.getRange("D:H").format.columnWidth = 15;
summary.freezePanes.freezeRows(4);

const csvText = (await fs.readFile(path.join(root, "reports", "ekip_karsilastirma_tablosu.csv"), "utf8")).replace(/^\uFEFF/, "");
const rows = csvText.trim().split(/\r?\n/).map((line) => {
  const cells = [];
  let current = "";
  let quoted = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') quoted = !quoted;
    else if (ch === "," && !quoted) { cells.push(current); current = ""; }
    else current += ch;
  }
  cells.push(current);
  return cells.map((v, i) => i >= 2 && v !== "" && !Number.isNaN(Number(v)) ? Number(v) : v);
});
detail.getRangeByIndexes(0, 0, rows.length, rows[0].length).values = rows;
detail.getRange(`A1:L1`).format = {
  fill: "#000000",
  font: { name: "Arial", size: 10, bold: true, color: "#FFFFFF" },
  horizontalAlignment: "center",
  verticalAlignment: "center",
  wrapText: true,
};
detail.getRange(`A2:L${rows.length}`).format.font = { name: "Arial", size: 9 };
detail.getRange(`C2:L${rows.length}`).format.horizontalAlignment = "right";
detail.getRange(`D2:G${rows.length}`).format.numberFormat = "0.0000";
detail.getRange(`H2:I${rows.length}`).format.numberFormat = "0.00";
detail.getRange(`J2:J${rows.length}`).format.numberFormat = "0.0000";
detail.getRange(`K2:L${rows.length}`).format.numberFormat = "0.00";
detail.getRange(`A1:L${rows.length}`).format.borders = { insideHorizontal: { style: "thin", color: "#E7E6E6" } };
detail.getRange("A:A").format.columnWidth = 22;
detail.getRange("B:B").format.columnWidth = 22;
detail.getRange("C:C").format.columnWidth = 11;
detail.getRange("D:L").format.columnWidth = 14;
detail.getRange(`A1:L${rows.length}`).format.autofitRows();
detail.freezePanes.freezeRows(1);
detail.showGridLines = false;

workbook.recalculate();
const out = await SpreadsheetFile.exportXlsx(workbook);
const outPath = path.join(outputDir, "SeymaNurAydin_Ekip_Karsilastirma.xlsx");
await out.save(outPath);

const reopened = await SpreadsheetFile.importXlsx(await FileBlob.load(outPath));
const check = await reopened.inspect({ kind: "sheet,table", maxChars: 5000, tableMaxRows: 8, tableMaxCols: 12 });
console.log(check.ndjson);
for (const [name, range, file] of [["Özet", "A1:H15", "xlsx_ozet.png"], ["Tüm Sonuçlar", "A1:L21", "xlsx_tum_sonuclar.png"]]) {
  const preview = await reopened.render({ sheetName: name, range, scale: 1.5, format: "png" });
  await fs.writeFile(path.join(outputDir, file), new Uint8Array(await preview.arrayBuffer()));
}
console.log(outPath);
