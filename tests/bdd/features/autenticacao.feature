Feature: Autenticação no CloudStudy
  Como estudante
  Quero acessar o CloudStudy com minha conta segura
  Para gerenciar meus notebooks e consultar meus materiais de estudo

  Scenario: Exibir tela de login para usuário não autenticado
    Given que acesso o CloudStudy sem sessão ativa
    Then devo visualizar a tela de entrada
    And o botão "Entrar ou criar conta" deve estar visível
    And a tela de notebooks deve permanecer oculta

  Scenario: Acessar a aplicação com sessão válida
    Given que estou autenticado como "ana@exemplo.com"
    And possuo 0 notebooks cadastrados
    When acesso o CloudStudy
    Then devo visualizar o e-mail "ana@exemplo.com" no cabeçalho
    And o botão "Sair" deve estar visível
    And a tela de entrada deve permanecer oculta

  Scenario: Exibir mensagem amigável quando o login é cancelado no provedor
    Given que acesso o CloudStudy com retorno de erro "access_denied"
    Then devo visualizar a tela de entrada
    And devo visualizar a mensagem de erro de login "O login foi cancelado ou recusado."
