# Roteiro sugerido para apresentação da Tarefa Final

Este roteiro demonstra os requisitos do enunciado em uma sequência curta e conectada. Use dados fictícios para a apresentação.

## Preparação antes da apresentação

1. Instalar as dependências com `python -m pip install -r requirements.txt`.
2. Iniciar com `python -m streamlit run app.py`.
3. Entrar no painel administrativo com `admin` / `admin`.
4. Cadastrar uma categoria e um produto com uma imagem pequena (PNG/JPG/WEBP).
5. Deixar o aplicativo aberto na tela de login para iniciar a demonstração.

## Demonstração sugerida

### 1. Administrador

- Entrar como administrador.
- Mostrar o painel e as opções de manutenção.
- Mostrar cadastro de produtos e o campo de upload de imagem.
- Mostrar a tela de distribuição de entrega e a listagem de vendas.

### 2. Cliente

- Sair do administrador.
- Abrir uma conta do tipo Cliente.
- Entrar como cliente e mostrar o catálogo com imagem.
- Adicionar um produto ao carrinho e mostrar a imagem no carrinho.
- Finalizar a compra.
- Abrir Minhas compras e mostrar os itens, os valores, as imagens e a situação `Pedido realizado`.

### 3. Entregador e fluxo de entrega

- Sair do cliente e abrir uma conta do tipo Entregador.
- Entrar como entregador e mostrar Meu perfil e Minhas entregas.
- Sair e voltar ao administrador.
- Distribuir o pedido recém-criado para esse entregador.
- Mostrar que a venda passa para `Pedido enviado`.
- Entrar novamente como entregador e confirmar a entrega.
- Voltar ao administrador ou cliente e mostrar a situação `Pedido entregue`.

### 4. Funcionalidade extra

- Voltar ao cliente que comprou o produto.
- Abrir Minhas compras e registrar uma avaliação de 1 a 5 estrelas com comentário.
- Voltar ao catálogo e mostrar a média das avaliações.

## Diagramas para explicar

- `diagrama_casos_de_uso.pdf`: explicar os quatro atores e os casos de uso relacionados.
- `diagrama_classes_dominio.pdf`: explicar as entidades, as relações e as multiplicidades.
- `diagrama_persistencia_12B.mmd`: usar apenas como material complementar para explicar a herança dos DAOs da Lista 12B.

## Dica

Não é necessário explicar cada linha de código. Mostre o fluxo completo, relacione as telas aos casos de uso e explique como as entidades se relacionam no diagrama de domínio.
