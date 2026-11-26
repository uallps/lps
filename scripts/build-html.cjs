const fs = require("node:fs");
const path = require("node:path");
const asciidoctor = require("@asciidoctor/core")();
const kroki = require("asciidoctor-kroki");

const root = process.cwd();
const modulesRoot = path.join(root, "modules");
const outputRoot = path.join(root, "build", "html");
const requested = process.argv.slice(2).map((value) => value.replace(/\\/g, "/"));

function walkPages() {
    const pages = [];

    for (const component of fs.readdirSync(modulesRoot, { withFileTypes: true })) {
        if (!component.isDirectory()) continue;

        const pagesDir = path.join(modulesRoot, component.name, "pages");
        if (!fs.existsSync(pagesDir)) continue;

        for (const entry of fs.readdirSync(pagesDir, { withFileTypes: true })) {
            if (!entry.isFile() || !entry.name.endsWith(".adoc")) continue;

            pages.push({
                component: component.name,
                name: entry.name,
                source: path.join(pagesDir, entry.name),
            });
        }
    }

    return pages.sort((a, b) =>
        `${a.component}/${a.name}`.localeCompare(`${b.component}/${b.name}`)
    );
}

function matchesRequest(page) {
    if (requested.length === 0) return true;

    const stem = path.basename(page.name, ".adoc");
    const relative = `${page.component}/${page.name}`;

    return requested.some((query) => {
        const normalized = query.replace(/^modules\//, "").replace(/^pages\//, "");
        return (
            normalized === page.name ||
            normalized === stem ||
            normalized === relative ||
            normalized === `${page.component}/${stem}`
        );
    });
}

function copyAssets(component) {
    const source = path.join(modulesRoot, component, "assets");
    if (!fs.existsSync(source)) return;

    const destination = path.join(outputRoot, component, "assets");
    fs.cpSync(source, destination, { recursive: true });
}

function buildPage(page) {
    const componentOutput = path.join(outputRoot, page.component);
    const output = path.join(
        componentOutput,
        page.name.replace(/\.adoc$/, ".html")
    );

    fs.mkdirSync(componentOutput, { recursive: true });
    copyAssets(page.component);

    const registry = asciidoctor.Extensions.create();
    kroki.register(registry);

    asciidoctor.convertFile(page.source, {
        backend: "html5",
        standalone: true,
        safe: "safe",
        to_file: output,
        mkdirs: true,
        extension_registry: registry,
        attributes: {
            "allow-uri-read": true,
            "imagesdir": "assets/images",
            "kroki-fetch-diagram": true,
            "source-highlighter": "highlight.js",
            "toc": "left",
        },
    });

    return output;
}

function writeIndex(pages) {
    const links = pages
        .map((page) => {
            const href = `${page.component}/${page.name.replace(/\.adoc$/, ".html")}`;
            const label = `${page.component} / ${page.name.replace(/\.adoc$/, "")}`;
            return `<li><a href="${href}">${label}</a></li>`;
        })
        .join("\n");

    const html = `<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LPS - HTML individuales</title>
<style>
body { max-width: 900px; margin: 3rem auto; padding: 0 1.5rem; font-family: system-ui, sans-serif; line-height: 1.5; }
h1 { margin-bottom: .4rem; }
p { color: #555; }
li { margin: .45rem 0; }
a { color: #1756a9; }
code { background: #f3f3f3; padding: .15rem .35rem; border-radius: .25rem; }
</style>
</head>
<body>
<h1>LPS - HTML individuales</h1>
<p>Generado con <code>npm run html</code>.</p>
<ul>
${links}
</ul>
</body>
</html>
`;

    fs.mkdirSync(outputRoot, { recursive: true });
    fs.writeFileSync(path.join(outputRoot, "index.html"), html);
}

const allPages = walkPages();
const selectedPages = allPages.filter(matchesRequest);

if (selectedPages.length === 0) {
    console.error(
        `No se ha encontrado ninguna pagina para: ${requested.join(", ")}`
    );
    process.exitCode = 1;
} else {
    const built = [];

    for (const page of selectedPages) {
        const output = buildPage(page);
        built.push(page);
        console.log(
            `OK  ${path.relative(root, page.source)} -> ${path.relative(root, output)}`
        );
    }

    writeIndex(requested.length === 0 ? allPages : built);
    console.log(
        `\nIndice: ${path.relative(root, path.join(outputRoot, "index.html"))}`
    );
}
