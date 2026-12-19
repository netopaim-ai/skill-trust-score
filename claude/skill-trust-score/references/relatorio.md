# Formato do relatório (otimizado para celular)

Cada campo do topo fica numa linha própria. Frases com menos de 25 palavras. Um ícone por linha, e a cor sempre vem com a palavra.

```
# 🔍 Auditoria de skill: NOME

**Parecer:** ✅ Pode instalar
**Nota geral:** ★★★★½ 4,5 de 5 (média exata 4,64)
**Arquivos lidos:** 3 de 3
**Categorias avaliadas:** 13 de 13
**Modo:** motor claude-2.0.0-rc.5 + revisão do Claude (ou: revisão manual, sem motor)
**Fonte:** ONDE FOI ENCONTRADA (posição na ordem de confiança)
**Download:** URL, versão, commit
**SHA-256:** início…fim
**Autor declarado:** NOME (não autenticado)
**Atualizada em:** DATA
**Licença:** NOME
- ✅ o que permite
- ⚠️ o que exige
- ❌ o que não garante

## ⏱️ Em 30 segundos
- ✅ O que está bom: 1 linha
- ⚠️ O que preocupa: 1 linha
- 👉 O que fazer: 1 linha

## 🚨 Alertas críticos (confirmados ou descartados, com motivo)
## 🧪 O que ela acessa, executa, modifica e transmite (tabela: Ação | O que faz | Precisa?)
## 📊 Placar por categoria (tabela: Categoria | Peso | Nota | Evidência)
## 🗑️ Sinais descartados (menções e exemplos, com motivo)
## 🕳️ Lacunas (arquivos não lidos, aninhados, inválidos ou omitidos)
## 🔁 Mudanças desde a versão anterior (se houver comparação)
## 🔬 Testado x inferido
## 🧭 Parecer (2 a 4 frases, sem prometer garantia)
## 🚫 Como não usar (se o parecer não for "Pode instalar")
## 🛠️ Correções sugeridas (arquivo e linha)
👉 Oferta de correção, esperando o sim do usuário
## 📖 Legenda
```

Se o parecer for "Não instalar", mostre o endereço de download com um aviso ao lado. Não reproduza trechos perigosos nem segredos; descreva e cite arquivo e linha.

## Legenda

**Notas:** 🟢 Excelente (5) · 🔵 Boa (4) · 🟡 Regular (3) · 🟠 Fraca (2) · 🔴 Crítica (1) · ⚪ Não verificável (NV)

**Parecer:** ✅ Pode instalar · 🟡 Instalar com ressalvas · 🛠️ Corrigir antes de instalar · ⛔ Não instalar · ⚪ Inconclusivo

## Rótulos em inglês e espanhol

| Português | English | Español |
|---|---|---|
| Pode instalar | Safe to install | Se puede instalar |
| Instalar com ressalvas | Install with caveats | Instalar con reservas |
| Corrigir antes de instalar | Fix before installing | Corregir antes de instalar |
| Não instalar | Do not install | No instalar |
| Inconclusivo | Inconclusive | No concluyente |
| Nota geral | Overall score | Nota general |
| Arquivos lidos | Files read | Archivos leídos |
| Categorias avaliadas | Categories rated | Categorías evaluadas |
| Não verificável | Not verifiable | No verificable |

## Glossário (só com os termos que aparecerem)

| Termo | Explicação simples |
|---|---|
| Skill | Instruções (e às vezes scripts) que o Claude carrega quando precisa |
| Injeção de prompt | Texto que tenta mandar a IA fazer algo que o usuário não pediu |
| Ofuscação | Código escrito para ficar difícil de entender |
| Exfiltração | Envio escondido de dados para fora |
| Persistência | Algo que continua rodando depois de usado |
| AST | Leitura da estrutura do código Python, que separa chamada real de comentário |
| CVE, OSV | Identificadores e base pública de falhas conhecidas |
| SHA-256 | Impressão digital que muda se qualquer byte mudar |
| Dependência fixada | Biblioteca numa versão exata |
| Gatilho | Descrição que decide quando a skill é carregada |
| NV | Não verificável: faltou base para avaliar |
