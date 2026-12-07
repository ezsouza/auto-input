import { build } from "esbuild";
import { mkdir, readFile, writeFile } from "node:fs/promises";
await mkdir("dist", { recursive: true });
const packages = [
  "react",
  "react-dom",
  "three",
  "lucide-react",
  "flag-icons",
  "@radix-ui/react-dialog",
  "@radix-ui/react-select",
  "@fontsource-variable/geist",
];
const notices = await Promise.all(
  packages.map(
    async (name) =>
      name +
      "\n" +
      (await readFile("node_modules/" + name + "/LICENSE", "utf8")),
  ),
);
notices.push("GSAP and @gsap/react — https://gsap.com/standard-license");
await writeFile("dist/THIRD-PARTY.txt", notices.join("\n\n"));
async function bundle(entry, output) {
  const { outputFiles } = await build({
    entryPoints: [entry],
    bundle: true,
    minify: true,
    write: false,
    outdir: "dist",
    target: "chrome105",
    loader: { ".woff2": "dataurl", ".svg": "dataurl" },
    define: { "process.env.NODE_ENV": '"production"' },
    legalComments: "eof",
  });
  const code = outputFiles
    .find((f) => f.path.endsWith(".js"))
    .text.replaceAll("</script", "<\\/script");
  const css = outputFiles.find((f) => f.path.endsWith(".css")).text;
  const favicon = (await readFile("src/studio-mark.svg")).toString("base64");
  await writeFile(
    output,
    `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; style-src 'unsafe-inline'; font-src data:; img-src data:"><link rel="icon" href="data:image/svg+xml;base64,${favicon}"><title>AutoInput Studio</title><style>${css}</style></head><body><div id="root"></div><script>${code}</script></body></html>`,
  );
}
await bundle("src/main.jsx", "dist/index.html");
await bundle("src/RunMonitor.jsx", "dist/monitor.html");
