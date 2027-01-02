<?php

namespace Tests\Feature;

use App\Models\Course;
use App\Models\CourseSection;
use App\Models\Registration;
use App\Models\Student;
use App\Models\Term;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class RegistrationTest extends TestCase
{
    use RefreshDatabase;

    private function createStudentUser(array $studentOverrides = []): array
    {
        $code = $studentOverrides['student_code'] ?? ('SV' . random_int(10000, 99999));
        $email = strtolower($code) . '@stl.test';

        $user = User::create([
            'name' => 'Sinh viên ' . $code,
            'username' => strtolower($code),
            'email' => $email,
            'password' => 'Lab@12345',
            'role' => 'student',
        ]);

        $student = Student::create(array_merge([
            'user_id' => $user->id,
            'student_code' => $code,
            'full_name' => 'Sinh viên ' . $code,
            'dob' => '2005-05-15',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K2023',
            'email' => $email,
            'phone' => '0901234567',
            'address' => 'Thành phố Hồ Chí Minh',
            'credit_balance' => 0,
        ], $studentOverrides));

        return [$user, $student];
    }

    private function createTerm(array $overrides = []): Term
    {
        return Term::create(array_merge([
            'code' => 'HK-' . random_int(100, 999),
            'name' => 'Học kỳ 1 năm học 2026–2027',
            'open_at' => now()->subDays(10)->format('Y-m-d H:i:s'),
            'close_at' => now()->addDays(20)->format('Y-m-d H:i:s'),
            'cancel_deadline' => now()->addDays(15)->format('Y-m-d H:i:s'),
            'is_active' => true,
        ], $overrides));
    }

    private function createSection(Term $term, array $overrides = []): CourseSection
    {
        $code = 'MH' . random_int(100, 999);
        $course = Course::create([
            'code' => $code,
            'name' => 'Môn học ' . $code,
            'credits' => 3,
        ]);

        return CourseSection::create(array_merge([
            'section_code' => $code . '-01',
            'course_id' => $course->id,
            'term_id' => $term->id,
            'capacity' => 2,
            'weekday' => 2,
            'start_time' => '08:00',
            'end_time' => '10:00',
            'room' => 'A101',
            'status' => 'published',
        ], $overrides));
    }

    // TC_RG_01 (RG01, RG07): Không cho đăng ký lớp thuộc học kỳ không hoạt động
    public function test_tc_rg_01_rejects_registration_for_inactive_term_section(): void
    {
        [$user, $student] = $this->createStudentUser();
        $inactiveTerm = $this->createTerm(['code' => 'HK-OLD', 'is_active' => false]);
        $section = $this->createSection($inactiveTerm);

        $response = $this->actingAs($user)
            ->from(route('sections.index'))
            ->post(route('registrations.store', $section));

        $response->assertSessionHasErrors('registration');
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $student->id,
            'section_id' => $section->id,
            'status' => 'active',
        ]);
    }

    // TC_RG_02 (RG02, RG07): Lớp đã đầy vẫn gửi POST trực tiếp -> server từ chối, không tăng sĩ số
    public function test_tc_rg_02_rejects_registration_when_section_is_full(): void
    {
        $term = $this->createTerm();
        $section = $this->createSection($term, ['capacity' => 1]);

        [$userA] = $this->createStudentUser();
        [$userB, $studentB] = $this->createStudentUser();

        // Sinh viên A đăng ký thành công (1/1)
        $this->actingAs($userA)
            ->post(route('registrations.store', $section))
            ->assertSessionHas('success');

        $activeBefore = Registration::where('section_id', $section->id)->where('status', 'active')->count();

        // Sinh viên B gửi POST thẳng dù lớp đã đầy
        $response = $this->actingAs($userB)
            ->from(route('sections.index'))
            ->post(route('registrations.store', $section));

        $response->assertSessionHasErrors('registration');
        $this->assertSame(
            $activeBefore,
            Registration::where('section_id', $section->id)->where('status', 'active')->count()
        );
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $studentB->id,
            'section_id' => $section->id,
            'status' => 'active',
        ]);
    }

    // TC_RG_03 (RG03, RG07): Không cho phép đăng ký trùng lặp cùng 1 lớp đang có hiệu lực
    public function test_tc_rg_03_rejects_duplicate_active_registration(): void
    {
        $term = $this->createTerm();
        $section = $this->createSection($term, ['capacity' => 5]);
        [$user, $student] = $this->createStudentUser();

        $this->actingAs($user)
            ->post(route('registrations.store', $section))
            ->assertSessionHas('success');

        // Gửi đăng ký lần 2 cho cùng lớp
        $response = $this->actingAs($user)
            ->from(route('sections.index'))
            ->post(route('registrations.store', $section));

        $response->assertSessionHasErrors('registration');
        $this->assertSame(
            1,
            Registration::where('student_id', $student->id)
                ->where('section_id', $section->id)
                ->where('status', 'active')
                ->count()
        );
    }

    // TC_RG_04 (RG04): Đăng ký hợp lệ tạo đúng 1 bản ghi active và hiển thị trong /registrations
    public function test_tc_rg_04_valid_registration_persists_and_shows_in_index(): void
    {
        $term = $this->createTerm();
        $section = $this->createSection($term, ['capacity' => 5]);
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('sections.index'))
            ->post(route('registrations.store', $section));

        $response->assertSessionHas('success', 'Đăng ký học phần thành công.');
        $this->assertDatabaseHas('registrations', [
            'student_id' => $student->id,
            'section_id' => $section->id,
            'status' => 'active',
        ]);

        $indexResponse = $this->actingAs($user)->get(route('registrations.index'));
        $indexResponse->assertOk();
        $indexResponse->assertSee($section->section_code);
    }

    // TC_RG_05 (RG05): Trang Môn học đăng ký chỉ hiển thị lớp thuộc học kỳ đang hoạt động
    public function test_tc_rg_05_index_only_shows_active_term_registrations(): void
    {
        $oldTerm = $this->createTerm(['code' => 'HK-OLD2', 'name' => 'HK Cũ 2025', 'is_active' => false]);
        $activeTerm = $this->createTerm(['code' => 'HK-NEW', 'name' => 'HK Hiện Tại 2026', 'is_active' => true]);

        $oldSection = $this->createSection($oldTerm, ['section_code' => 'OLD-01']);
        $activeSection = $this->createSection($activeTerm, ['section_code' => 'NEW-01']);

        [$user, $student] = $this->createStudentUser();

        Registration::create([
            'student_id' => $student->id,
            'section_id' => $oldSection->id,
            'status' => 'active',
        ]);
        Registration::create([
            'student_id' => $student->id,
            'section_id' => $activeSection->id,
            'status' => 'active',
        ]);

        $response = $this->actingAs($user)->get(route('registrations.index'));

        $response->assertOk();
        $response->assertSee('HK Hiện Tại 2026');
        $response->assertSee('NEW-01');
        $response->assertDontSee('OLD-01');
    }

    // TC_RG_06 (RG06, RG07): Hủy đăng ký thành công; không thể hủy lần 2
    public function test_tc_rg_06_cancel_deactivates_and_cannot_cancel_twice(): void
    {
        $term = $this->createTerm();
        $section = $this->createSection($term, ['capacity' => 5]);
        [$user, $student] = $this->createStudentUser();

        $this->actingAs($user)
            ->post(route('registrations.store', $section))
            ->assertSessionHas('success');

        $registration = Registration::where('student_id', $student->id)
            ->where('section_id', $section->id)
            ->firstOrFail();

        // Hủy lần 1: thành công
        $cancelResponse = $this->actingAs($user)
            ->from(route('registrations.index'))
            ->delete(route('registrations.destroy', $registration));

        $cancelResponse->assertSessionHas('success', 'Đã hủy đăng ký và cập nhật học phí.');
        $this->assertNotSame('active', $registration->fresh()->status);

        // Hủy lần 2: phải bị từ chối kèm thông báo lỗi
        $secondCancel = $this->actingAs($user)
            ->from(route('registrations.index'))
            ->delete(route('registrations.destroy', $registration));

        $secondCancel->assertSessionHasErrors('registration');
    }
}