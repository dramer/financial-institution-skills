# Card data and US banking rules to ask about

For systems that take card payments, or that belong to a US bank or credit union. A starting list, checked 2027-01-01. It is not complete and is not legal advice. Confirm with compliance which rules apply, and check the current text. State law, contracts and the institution's policies may require more.

| When the system involves | Ask about | Source |
|---|---|---|
| Customer information at a bank | A written information security program, with access controls, encryption, monitoring and service provider oversight considered | Interagency guidelines, for example [12 CFR 30, Appendix B](https://www.law.cornell.edu/cfr/text/12/part-30/appendix-B) (OCC) |
| Member information at a federally insured credit union | The equivalent safeguards | [12 CFR 748, Appendix A](https://www.law.cornell.edu/cfr/text/12/appendix-A_to_part_748) |
| A serious computer-security incident at a bank | Notice to the regulator as soon as possible and no later than 36 hours after determining that a notification incident occurred | For example [12 CFR 304, Subpart C](https://www.ecfr.gov/current/title-12/chapter-III/subchapter-A/part-304/subpart-C) (FDIC). The OCC and Federal Reserve have matching rules. |
| A reportable cyber incident at a federally insured credit union | Notice to the NCUA as soon as possible and no later than 72 hours after reasonably believing that one occurred | [12 CFR 748.1(c)](https://www.law.cornell.edu/cfr/text/12/748.1) |
| Electronic fund transfers | Evidence of compliance kept for at least 2 years | [12 CFR 1005.13(b)](https://www.law.cornell.edu/cfr/text/12/1005.13) |
| Credit applications | Records generally kept 25 months after notice of action taken for consumer credit, and 12 months for most business credit. Exceptions apply. | [12 CFR 1002.12(b)](https://www.law.cornell.edu/cfr/text/12/1002.12) |
| Payment card data | Audit log history kept at least 12 months, with the latest 3 months immediately available | PCI DSS v4.0.1, requirement 10.5.1. This is an industry standard, not a federal rule. |

Examiners' expectations for continuity, recovery and operations are in the [FFIEC IT Examination Handbook](https://ithandbook.ffiec.gov/). It does not set one recovery time for every system, so never cite it as the source of a specific number.

An investigation, lawsuit or legal hold can extend any retention period.
