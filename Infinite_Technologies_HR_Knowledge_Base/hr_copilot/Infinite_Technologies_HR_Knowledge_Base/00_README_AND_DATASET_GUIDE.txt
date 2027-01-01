INFINITE TECHNOLOGIES PVT. LTD.
FICTIONAL HR COPILOT KNOWLEDGE BASE
Version: 1.0 | Effective date: 01 January 2026 | Review date: 01 January 2027
Status: Entire dataset is synthetic and created for demonstration/testing.

PURPOSE
This repository supplies fictional company knowledge to an HR Copilot using Llama 3.2 3B Instruct with Retrieval-Augmented Generation (RAG) and a text vector database. It is designed for concise, evidence-grounded answers to employees, managers and HR staff.

COMPANY PROFILE
Company: Infinite Technologies Pvt. Ltd.
Industry: IT services, software engineering, data and AI solutions.
Head office: Coimbatore, Tamil Nadu, India (fictional).
Workforce: 1,000 fictional employees.
Operating locations: Coimbatore, Chennai, Bengaluru, Hyderabad and Pune (fictional).
Work model: Hybrid, with role- and project-dependent exceptions.
Working language: English; local-language support may be provided by HR.
Normal working week: Monday to Friday, unless a roster or client schedule applies.

IMPORTANT FICTIONALITY AND LEGAL DISCLAIMER
Every policy, address, person, employee ID, salary, benefit, date, event and company detail in this repository is invented. It is not an actual policy of any real employer and must not be represented as legal advice or as a statement of current Indian law. Before real deployment, replace the fictional rules with approved company documents and have India-specific employment, tax, privacy and statutory provisions reviewed by qualified professionals.

REPOSITORY CONTENTS
01_company_profile_and_governance.txt - company facts, roles, governance and document control.
02_employment_and_workplace_policy.txt - employment lifecycle, conduct, equal opportunity and workplace rules.
03_working_hours_attendance_and_hybrid_work.txt - work schedules, attendance, remote work and overtime process.
04_leave_and_holidays_policy.txt - fictional leave types, eligibility and request process.
05_payroll_compensation_and_reimbursements.txt - payroll calendar, salary components and claims.
06_benefits_wellbeing_and_employee_support.txt - benefits and support programmes.
07_recruitment_onboarding_and_exit.txt - hiring, joining, transfers and separation.
08_performance_learning_and_career.txt - performance, learning and career development.
09_grievance_discipline_and_posh_process.txt - grievance, investigations, anti-harassment and escalation.
10_information_security_privacy_and_it_use.txt - security, data handling and acceptable use.
11_manager_and_hr_operating_workflows.txt - role-specific workflows and approvals.
12_employee_faq_and_answer_examples.txt - concise example answers.
13_rag_grounding_and_access_control_rules.txt - retrieval and response rules.
14_data_dictionary_and_employee_dataset_notes.txt - synthetic employee dataset definitions.
15_copilot_test_questions_and_expected_behaviour.txt - test prompts and expected behaviour.
employees_1000.txt - 1,000 synthetic employee profiles in plain text, one record per employee.

RAG IMPLEMENTATION NOTES
- Ingest each file as UTF-8 plain text.
- Keep the source filename and document version as metadata.
- Recommended chunk size: approximately 500-900 tokens, with 80-120 token overlap. Keep headings with the paragraphs they govern.
- Do not split a policy rule from its eligibility, exception, approval or effective-date paragraph.
- Use separate metadata fields: doc_id, title, version, effective_date, review_date, department, access_scope, record_type.
- Filter retrieval by access_scope before sending context to the model.
- General policy documents may be visible to all authenticated users. Individual employee records are restricted to the employee concerned and authorized HR personnel; managers may see only records permitted for their direct reports and role.
- Do not place unrestricted employee salary, bank, identity, medical or grievance details into a shared index. Use a separate secured store and backend authorization.
- RAG provides evidence at answer time. It does not update or fine-tune the model weights.

DEFAULT COPILOT BEHAVIOUR
Answer in concise, clear English. Use only retrieved company sources for company-specific facts. State the relevant policy or process. If the source does not answer the question, say that the knowledge base does not contain enough approved information and direct the user to HR. Never invent policy values, employee records, approval outcomes or legal conclusions.
