USE petshop;

DROP USER IF EXISTS 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';
DROP ROLE IF EXISTS 'role_atendimento';

CREATE ROLE 'role_atendimento';

GRANT SELECT                 ON petshop.vw_agenda_atendimentos TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Pessoa                 TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Cliente                TO 'role_atendimento';
GRANT SELECT, INSERT, UPDATE ON petshop.Animal                 TO 'role_atendimento';
GRANT SELECT                 ON petshop.Servico                TO 'role_atendimento';
GRANT SELECT                 ON petshop.Produto                TO 'role_atendimento';

CREATE USER 'ana_recepcao'@'localhost'   IDENTIFIED BY 'Recepcao@2026';
CREATE USER 'bruno_recepcao'@'localhost' IDENTIFIED BY 'Recepcao@2026';

GRANT 'role_atendimento' TO 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';

SET DEFAULT ROLE 'role_atendimento' TO 'ana_recepcao'@'localhost', 'bruno_recepcao'@'localhost';

FLUSH PRIVILEGES;

SELECT user, host FROM mysql.user;
SHOW GRANTS FOR 'role_atendimento';
SHOW GRANTS FOR 'ana_recepcao'@'localhost';
SHOW GRANTS FOR 'bruno_recepcao'@'localhost';
