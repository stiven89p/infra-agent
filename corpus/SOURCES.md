# Fuentes del corpus RAG

Todas las fuentes son públicas y verificables. Las citas del agente usan el **identificador de documento** (columna `doc`) y la **página física del PDF** (empezando en 1) o la **sección** en los textos (RFC y capítulos HTML).

| doc | Título | Autor / editor | Año | URL | Licencia |
|---|---|---|---|---|---|
| `nist-sp-800-145` | The NIST Definition of Cloud Computing (SP 800-145) | P. Mell, T. Grance – NIST | 2011 | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf | Dominio público (gobierno de EE. UU.) |
| `nist-sp-800-34r1` | Contingency Planning Guide for Federal Information Systems (SP 800-34 Rev. 1) | M. Swanson et al. – NIST | 2010 | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-34r1.pdf | Dominio público (gobierno de EE. UU.) |
| `aws-reliability-pillar` | Reliability Pillar – AWS Well-Architected Framework | Amazon Web Services | 2024 | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/reliability-pillar/wellarchitected-reliability-pillar.pdf | Documentación pública de AWS (uso académico, citada) |
| `sre-book-embracing-risk` | Site Reliability Engineering, Cap. 3: Embracing Risk | M. Alvidrez; B. Beyer et al. (eds.) – Google / O'Reilly | 2017 | https://sre.google/sre-book/embracing-risk/ | CC BY-NC-ND 4.0 |
| `sre-book-service-level-objectives` | Site Reliability Engineering, Cap. 4: Service Level Objectives | C. Jones, J. Wilkes, N. Murphy, C. Smith – Google / O'Reilly | 2017 | https://sre.google/sre-book/service-level-objectives/ | CC BY-NC-ND 4.0 |
| `rfc1918` | RFC 1918: Address Allocation for Private Internets | Y. Rekhter et al. – IETF | 1996 | https://www.rfc-editor.org/rfc/rfc1918.txt | IETF Trust (libre distribución) |
| `rfc4632` | RFC 4632: Classless Inter-domain Routing (CIDR) | V. Fuller, T. Li – IETF | 2006 | https://www.rfc-editor.org/rfc/rfc4632.txt | IETF Trust (libre distribución) |
| `rfc791` | RFC 791: Internet Protocol | J. Postel – IETF | 1981 | https://www.rfc-editor.org/rfc/rfc791.txt | IETF Trust (libre distribución) |

Notas:
- Los capítulos del SRE Book se descargaron como HTML y se convirtieron a texto plano sin modificar el contenido. Solo se quitó la navegación y el índice del sitio; los encabezados `##` del texto son las secciones que se citan.
- Los documentos están en inglés. Los embeddings `bge-m3` son multilingües, así que una pregunta en español recupera fragmentos en inglés, y el agente responde en español citando la fuente original.
