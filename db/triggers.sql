DROP TRIGGER IF EXISTS attendance_increment_total_check_ins;

CREATE TRIGGER attendance_increment_total_check_ins
AFTER INSERT ON attendance
FOR EACH ROW
BEGIN
    UPDATE members
    SET total_check_ins = COALESCE(total_check_ins, 0) + 1
    WHERE id = NEW.member_id;
END;

