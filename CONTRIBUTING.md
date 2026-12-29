# Contribuição

Adicione recursos que ajudem a estudar, desenvolver ou praticar programação. Procure pelo nome e pelo endereço no [guia](README.md) e nos [cursos](CURSOS.md) antes de abrir o PR. Use a categoria mais específica, uma descrição objetiva em português e o endereço direto do recurso. Informe no PR se você mantém o projeto, se ele exige cadastro e como funciona o acesso.

Edite `README.md` ou `CURSOS.md` para as tabelas manuais. Siga as colunas `Nome | Descrição | Site` e a ordem da seção.

## Escolher um modelo

Ao abrir uma issue no GitHub, selecione o formulário na lista. Para um PR, copie o modelo correspondente para a descrição ou acrescente `template=nome-do-arquivo.md` à URL de comparação do seu branch. Se a URL já tiver parâmetros, use `&template=`. O PR aberto sem um parâmetro usa o modelo geral.

| Caso | Formulário de issue | Modelo de PR |
| --- | --- | --- |
| Sugerir um site, curso, ferramenta ou modelo de IA | [Novo recurso](.github/ISSUE_TEMPLATE/novo-recurso.yml) | [novo-recurso.md](.github/PULL_REQUEST_TEMPLATE/novo-recurso.md) |
| Corrigir ou remover um link ou recurso | [Manutenção de recurso](.github/ISSUE_TEMPLATE/manutencao-de-recurso.yml) | [manutencao-de-recurso.md](.github/PULL_REQUEST_TEMPLATE/manutencao-de-recurso.md) |
| Relatar ou corrigir um erro no site, na busca ou na automação | [Bug](.github/ISSUE_TEMPLATE/bug.yml) | [bug.md](.github/PULL_REQUEST_TEMPLATE/bug.md) |
| Propor ou entregar uma melhoria de funcionalidade | [Melhoria](.github/ISSUE_TEMPLATE/melhoria.yml) | [melhoria.md](.github/PULL_REQUEST_TEMPLATE/melhoria.md) |
| Atualizar documentação, textos ou trilhas de estudo | [Documentação e trilhas](.github/ISSUE_TEMPLATE/documentacao.yml) | [documentacao.md](.github/PULL_REQUEST_TEMPLATE/documentacao.md) |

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
