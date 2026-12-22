import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";

export default defineConfig({
  site: "https://strix-engineering-studio.github.io",
  base: "/racerapi",
  output: "static",
  integrations: [
    starlight({
      title: "RacerAPI",
      description:
        "A modular Python API framework built on FastAPI, with explicit contracts and a NestJS-inspired architecture.",
      social: [
        { icon: "github", label: "GitHub", href: "https://github.com/strix-engineering-studio/racerapi" },
      ],
      sidebar: [
        { label: "Start here", items: ["index", "getting-started", "project-structure"] },
        {
          label: "Core concepts",
          items: [
            "core/architecture",
            "core/module-system",
            "core/dependency-injection",
            "core/contracts",
            "core/error-handling",
          ],
        },
        {
          label: "CLI",
          items: ["cli/overview", "cli/commands", "cli/generators"],
        },
        {
          label: "Database",
          items: ["database/overview", "database/migrations"],
        },
        {
          label: "Quality",
          items: ["testing/overview", "testing/fixtures", "architecture/rules", "architecture/enforcement"],
        },
        "deployment/production",
        "demo",
        "compatibility",
      ],
      editLink: {
        baseUrl: "https://github.com/strix-engineering-studio/racerapi/edit/main/docs-site/",
      },
    }),
  ],
});
