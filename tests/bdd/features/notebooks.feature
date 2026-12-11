Feature: Gestão de Notebooks
  Como estudante autenticado
  Quero criar, visualizar, editar e excluir notebooks
  Para organizar meus estudos por matéria

  Scenario: Exibir estado vazio quando não há notebooks cadastrados
    Given que estou autenticado como "ana@exemplo.com"
    And possuo 0 notebooks cadastrados
    When acesso o CloudStudy
    Then devo visualizar a mensagem de lista vazia "Crie seu primeiro notebook"

  Scenario: Listar notebooks existentes
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao       |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO     |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WB | Criptografia          | Chaves e hashes |
    When acesso o CloudStudy
    Then devo visualizar o notebook "Sistemas Operacionais" na lista
    And devo visualizar o notebook "Criptografia" na lista

  Scenario: Criar um novo notebook com sucesso
    Given que estou autenticado como "ana@exemplo.com"
    And possuo 0 notebooks cadastrados
    When acesso o CloudStudy
    And crio um notebook com nome "Inteligência Artificial" e descrição "Busca e heurísticas"
    Then o notebook aberto deve exibir o título "Inteligência Artificial"
    And o notebook aberto deve exibir a descrição "Busca e heurísticas"

  Scenario: Impedir criação de notebook sem nome
    Given que estou autenticado como "ana@exemplo.com"
    And possuo 0 notebooks cadastrados
    When acesso o CloudStudy
    And tento salvar um notebook sem informar o nome
    Then devo visualizar o erro de formulário "Dê um nome ao notebook."

  Scenario: Editar o nome de um notebook aberto
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And edito o notebook para o nome "SO Avançado"
    Then o notebook aberto deve exibir o título "SO Avançado"

  Scenario: Excluir um notebook aberto após confirmação
    Given que estou autenticado como "ana@exemplo.com"
    And possuo os seguintes notebooks cadastrados:
      | id                         | nome                  | descricao   |
      | 01JD5ZK3Q8X7M2N4P6R8T0V2WA | Sistemas Operacionais | Aulas de SO |
    When acesso o CloudStudy
    And abro o notebook "Sistemas Operacionais"
    And excluo o notebook atual confirmando a ação
    Then devo visualizar a mensagem de lista vazia "Crie seu primeiro notebook"
