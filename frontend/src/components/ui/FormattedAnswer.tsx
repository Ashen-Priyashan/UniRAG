import type { ReactNode } from "react";

const mathSymbols: Record<string, string> = {
  alpha: "α",
  beta: "β",
  gamma: "γ",
  delta: "δ",
  epsilon: "ε",
  theta: "θ",
  lambda: "λ",
  mu: "μ",
  pi: "π",
  sigma: "σ",
  omega: "ω",
  Delta: "Δ",
  infty: "∞",
  times: "×",
  cdot: "·",
  le: "≤",
  leq: "≤",
  ge: "≥",
  geq: "≥",
  neq: "≠",
  approx: "≈",
 rightarrow: "→",
};

function formatMath(expression: string, keyPrefix: string): ReactNode {
  const normalized = expression
    .replace(/\\text\{([^}]*)\}/g, "$1")
    .replace(/\\([A-Za-z]+)/g, (_, command: string) => mathSymbols[command] ?? command);
  const tokens = normalized.split(/([_^](?:\{[^}]*\}|[^\s{}]))/g);

  return (
    <span key={keyPrefix} className="whitespace-nowrap font-serif italic" aria-label={`Math expression: ${expression}`}>
      {tokens.map((token, index) => {
        const subscript = token.match(/^_\{?(.*?)\}?$/);
        if (subscript) return <sub key={`${keyPrefix}-sub-${index}`} className="text-[0.75em]">{subscript[1]}</sub>;
        const superscript = token.match(/^\^\{?(.*?)\}?$/);
        if (superscript) return <sup key={`${keyPrefix}-sup-${index}`} className="text-[0.75em]">{superscript[1]}</sup>;
        return token;
      })}
    </span>
  );
}

function formatInline(text: string, keyPrefix: string): ReactNode[] {
  const tokens = text.split(/(\$\$[^$]+\$\$|\$[^$\n]+\$|\\\([^\n]+?\\\)|\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);

  return tokens.map((token, index) => {
    const key = `${keyPrefix}-${index}`;
    if ((token.startsWith("$") && token.endsWith("$")) || (token.startsWith("\\(") && token.endsWith("\\)"))) {
      const expression = token.startsWith("\\(") ? token.slice(2, -2) : token.replace(/^\$\$?/, "").replace(/\$\$?$/, "");
      return formatMath(expression, key);
    }
    if (token.startsWith("**") && token.endsWith("**")) {
      return <strong key={key} className="font-semibold text-slate-950">{token.slice(2, -2)}</strong>;
    }
    if (token.startsWith("*") && token.endsWith("*")) {
      return <em key={key}>{token.slice(1, -1)}</em>;
    }
    if (token.startsWith("`") && token.endsWith("`")) {
      return <code key={key} className="rounded bg-slate-200/70 px-1 py-0.5 font-mono text-[0.9em]">{token.slice(1, -1)}</code>;
    }
    return token;
  });
}

function isBlockStart(line: string) {
  return /^(#{1,6}\s+|[-*]\s+|\d+\.\s+|---+$|\*\*\*+$)/.test(line);
}

export default function FormattedAnswer({ text }: { text: string }) {
  const lines = text.replace(/\r\n?/g, "\n").split("\n");
  const blocks: ReactNode[] = [];
  let index = 0;

  while (index < lines.length) {
    const line = lines[index].trim();
    if (!line) {
      index += 1;
      continue;
    }

    const heading = line.match(/^(#{1,6})\s+(.+)$/);
    if (heading) {
      const level = heading[1].length;
      const className = level <= 2
        ? "mt-1 text-base font-semibold tracking-tight text-slate-950"
        : "mt-1 text-sm font-semibold text-slate-900";
      blocks.push(<h3 key={`heading-${index}`} className={className}>{formatInline(heading[2], `heading-${index}`)}</h3>);
      index += 1;
      continue;
    }

    if (/^(---+|\*\*\*+)$/.test(line)) {
      blocks.push(<hr key={`rule-${index}`} className="my-3 border-slate-200" />);
      index += 1;
      continue;
    }

    const unordered = line.match(/^[-*]\s+(.+)$/);
    const ordered = line.match(/^\d+\.\s+(.+)$/);
    if (unordered || ordered) {
      const isOrdered = Boolean(ordered);
      const items: Array<{ line: string; key: number }> = [];
      while (index < lines.length) {
        const current = lines[index].trim();
        const match = isOrdered ? current.match(/^\d+\.\s+(.+)$/) : current.match(/^[-*]\s+(.+)$/);
        if (!match) break;
        items.push({ line: match[1], key: index });
        index += 1;
      }
      const ListTag = isOrdered ? "ol" : "ul";
      blocks.push(
        <ListTag key={`list-${items[0].key}`} className={`my-2 space-y-1 pl-5 text-sm leading-6 ${isOrdered ? "list-decimal" : "list-disc"}`}>
          {items.map((item) => <li key={item.key}>{formatInline(item.line, `item-${item.key}`)}</li>)}
        </ListTag>,
      );
      continue;
    }

    const paragraphStart = index;
    const paragraphLines: string[] = [];
    while (index < lines.length && lines[index].trim() && (index === paragraphStart || !isBlockStart(lines[index].trim()))) {
      paragraphLines.push(lines[index].trim());
      index += 1;
    }
    blocks.push(<p key={`paragraph-${paragraphStart}`} className="text-sm leading-6 text-slate-700">{formatInline(paragraphLines.join(" "), `paragraph-${paragraphStart}`)}</p>);
  }

  return <div className="space-y-3">{blocks}</div>;
}
