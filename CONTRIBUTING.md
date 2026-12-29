# Contribuição

Adicione recursos que ajudem a estudar, desenvolver ou praticar programação. Procure pelo nome e pelo endereço no [guia](README.md) e nos [cursos](CURSOS.md) antes de abrir o PR. Use a categoria mais específica, uma descrição objetiva em português e o endereço direto do recurso. Informe no PR se você mantém o projeto, se ele exige cadastro e como funciona o acesso.

Edite `README.md` ou `CURSOS.md` para as tabelas manuais. Siga as colunas `Nome | Descrição | Site` e a ordem da seção.

## Recursos de IA

A tabela de Inteligência Artificial vem dos arquivos em [catalogo/ia](catalogo/ia). Para incluir um recurso, crie um JSON com nome de arquivo em minúsculas e palavras separadas por hífen.

```json
{
  "nome": "Nome do recurso",
  "descricao": "Descrição objetiva em português.",
  "url": "https://example.org/",
  "idiomas": ["pt", "en"],
  "nivel": "iniciante",
  "acesso": "gratuito"
}
```

`nome`, `descricao` e `url` são obrigatórios. Use `pt`, `en`, `zh` ou `multilíngue` em `idiomas`. Use `iniciante`, `intermediário` ou `avançado` em `nivel` e `gratuito`, `freemium` ou `pago` em `acesso`. Preencha esses campos apenas quando houver informação suficiente.

## Gerar e verificar

Com Python 3.10 ou superior, execute na raiz:

```sh
python scripts/catalogo.py
python scripts/catalogo.py --check --base HEAD
python -m http.server 8000
```

Abra `http://localhost:8000/busca.html`. Inclua o README e o índice gerados no PR quando mudarem. Se houver conflito nesses arquivos, preserve as fontes de ambas as alterações e gere os arquivos de novo.

O GitHub Actions verifica os links novos ou alterados no PR. URLs inválidas e respostas 404 ou 410 confirmadas bloqueiam a checagem. Redirecionamentos, bloqueios de acesso e falhas temporárias aparecem no resumo. A varredura semanal reporta ocorrências no acervo completo. Para rodar a verificação localmente, instale o curl e use `python scripts/links.py --base HEAD` ou omita a base para verificar todo o acervo.
