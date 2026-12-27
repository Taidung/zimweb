/**
 * Shared modular types for ZIM WEB Student, Teacher, and Admin portals (TSK-120D).
 */

export interface PortalClassSummary {
  id: string;
  code: string;
  name: string;
  enrolled_count: number;
  max_students: number;
  skills_taught: string[];
  teacher_name?: string;
}

export interface PortalStudentRow {
  id: string;
  code?: string;
  name: string;
  classCode?: string;
  teacher?: string;
  placement?: number | null;
  target?: number | null;
  current?: number | null;
  attendance?: string;
  status: string;
  phone?: string;
}
