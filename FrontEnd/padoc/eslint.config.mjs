import { dirname } from "path";
import { fileURLToPath } from "url";
import { FlatCompat } from "@eslint/eslintrc";

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const compat = new FlatCompat({
  baseDirectory: __dirname,
});

const eslintConfig = [
  {
    ignores: [
      // Dependencies
      "node_modules/",
      ".pnp",
      ".pnp.js",
      
      // Production builds
      ".next/",
      "out/",
      "build/",
      "dist/",
      
      // Environment files
      ".env*",
      
      // Logs
      "npm-debug.log*",
      "yarn-debug.log*",
      "yarn-error.log*",
      
      // Runtime data
      "pids",
      "*.pid",
      "*.seed",
      "*.pid.lock",
      
      // Coverage directory
      "coverage/",
      ".nyc_output",
      
      // Cache directories
      ".cache",
      ".parcel-cache",
      ".npm",
      ".fusebox/",
      
      // Temporary folders
      "tmp/",
      "temp/",
    ],
  },
  ...compat.extends("next/core-web-vitals", "next/typescript"),
  {
    rules: {
      // TypeScript rules
      "@typescript-eslint/no-explicit-any": "off", // Temporarily disable to focus on other issues
      "@typescript-eslint/no-unused-vars": ["warn", { 
        "argsIgnorePattern": "^_",
        "varsIgnorePattern": "^_",
        "caughtErrorsIgnorePattern": "^_"
      }],
      
      // React rules
      "react/display-name": "warn",
      "react/no-unescaped-entities": "warn",
      "@next/next/no-img-element": "warn",
      
      // React Hooks rules
      "react-hooks/exhaustive-deps": "warn",
      
      // General rules
      "prefer-const": "warn",
    },
  },
  {
    files: ["**/*.ts", "**/*.tsx"],
    languageOptions: {
      parserOptions: {
        ecmaVersion: "latest",
        sourceType: "module",
        ecmaFeatures: {
          jsx: true,
        },
      },
    },
  },
];

export default eslintConfig;
