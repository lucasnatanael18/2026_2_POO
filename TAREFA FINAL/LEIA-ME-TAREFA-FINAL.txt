# Tarefa Final — Sistema de Comércio Eletrônico (POO)

Projeto integrado das Listas 07, 09, 10, 11 e 12, ampliado conforme o enunciado **Tarefa Final – POO**.

## Entregáveis solicitados pelo professor

1. **Diagrama de casos de uso** — `diagrama_casos_de_uso.pdf` (também disponível em PNG, SVG e fonte Graphviz `.dot`).
2. **Diagrama de classes de domínio (entidades)** — `diagrama_classes_dominio.pdf` (também disponível em PNG, SVG e fonte Graphviz `.dot`).
3. **Código da aplicação** — arquivos Python desta pasta.

O diagrama `diagrama_persistencia_12B.mmd` é um artefato adicional da Lista 12B. Ele não substitui o diagrama de classes de domínio solicitado na Tarefa Final.

## Requisitos da Tarefa Final atendidos

| Item | Requisito do enunciado | Implementação |
|---|---|---|
| I | Manter produtos com imagem | Cadastro/edição de produto com upload de imagem. |
| II | Listar produtos com imagem | Catálogo do cliente exibe a imagem cadastrada. |
| III | Visualizar carrinho com imagem | Carrinho exibe imagem, quantidade e subtotal. |
| IV | Listar compras com itens e imagens | Histórico mostra dados da venda e cópias das imagens dos itens comprados. |
| V | Abrir conta de entregador | Cadastro público permite escolher Cliente ou Entregador. |
| VI | Visualizar perfil | Cliente e entregador podem consultar/alterar seus próprios dados. |
| VII | Manter entregadores | Administrador lista, cadastra, atualiza e exclui entregadores (a exclusão é bloqueada quando há pedidos históricos vinculados). |
| VIII | Distribuir entrega | Administrador atribui pedido a entregador; situação passa a `Pedido enviado`. |
| IX | Listar vendas | Administrador consulta pedidos, itens, entregador e situação. |
| X | Visualizar minhas entregas | Entregador visualiza apenas pedidos atribuídos à sua conta. |
| XI | Confirmar entrega | Entregador atribuído confirma; situação passa a `Pedido entregue`. |
| XII | Nova funcionalidade | Avaliação de produtos por clientes que compraram o produto, com nota de 1 a 5 e comentário. |

### Situações de entrega

- `Pedido realizado`: compra concluída, aguardando atribuição.
- `Pedido enviado`: pedido atribuído a um entregador.
- `Pedido entregue`: entregador confirmou o recebimento pelo cliente.

## Tecnologias e organização

- Python 3.10 ou superior recomendado.
- Streamlit para a interface.
- Persistência em arquivos JSON na pasta `dados/`.
- `DAO` genérico com DAOs especializados por herança, preservando o trabalho da Lista 12B.
- Senhas armazenadas com hash PBKDF2-HMAC-SHA256 e salt individual.
- Imagens armazenadas como data URI no produto e copiadas para o item da venda, preservando o histórico.

## Como executar no VS Code

Abra esta pasta no VS Code e execute no terminal:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

Instale as dependências e inicie:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

O navegador abrirá a aplicação localmente.

## Acesso inicial do administrador

- E-mail: `admin`
- Senha: `admin`

A conta administrativa é criada automaticamente no primeiro início. É uma credencial de demonstração acadêmica: altere-a antes de qualquer uso real. Não publique dados pessoais nem use a aplicação como sistema comercial de produção.

## Testes automatizados

Com o ambiente virtual ativo:

```bash
python -m unittest -v
```

Os testes usam diretórios temporários e não devem apagar ou alterar os dados reais da pasta `dados/`.

## Dados e cópias de segurança

- Os JSON são criados automaticamente dentro de `dados/`.
- Faça uma cópia da pasta `dados/` antes de substituir arquivos ou testar uma versão nova.
- A versão atual não migra automaticamente os JSON das listas anteriores. Se já houver cadastros antigos, mantenha um backup e faça a migração de forma controlada antes de iniciar com os dados novos.
- As imagens são codificadas dentro dos JSON; imagens grandes aumentam o tamanho dos arquivos de dados.

## Observações para a apresentação

Sugestão de demonstração: (1) entrar como administrador; (2) cadastrar categoria e produto com imagem; (3) abrir conta como cliente, adicionar produto e comprar; (4) abrir conta como entregador; (5) voltar ao administrador e distribuir o pedido; (6) entrar como entregador e confirmar a entrega; (7) voltar ao cliente, consultar a compra e avaliar o produto.

Os diagramas estão em `diagramas/` (fontes `.dot`) e também exportados para PNG/SVG/PDF. O arquivo `.dot` pode ser editado com qualquer editor de texto e renderizado com Graphviz.
