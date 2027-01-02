<?php

namespace Tests\Feature;

use App\Models\Student;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class ProfileTest extends TestCase
{
    use RefreshDatabase;

    private function createStudentUser(array $studentOverrides = [], array $userOverrides = []): array
    {
        $code = $studentOverrides['student_code'] ?? ('SV' . random_int(10000, 99999));
        $email = $userOverrides['email'] ?? (strtolower($code) . '@stl.test');

        $user = User::create(array_merge([
            'name' => 'Sinh viên ' . $code,
            'username' => strtolower($code),
            'email' => $email,
            'password' => 'Lab@12345',
            'role' => 'student',
        ], $userOverrides));

        $student = Student::create(array_merge([
            'user_id' => $user->id,
            'student_code' => $code,
            'full_name' => 'Sinh viên ' . $code,
            'dob' => '2005-05-15',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K2023',
            'email' => $email,
            'phone' => '0901234567',
            'address' => '123 Đường Số 1, TP.HCM',
            'credit_balance' => 100000,
            'preferred_contact_method' => 'email',
            'emergency_contact_name' => null,
            'emergency_contact_phone' => null,
        ], $studentOverrides));

        return [$user, $student];
    }

    private function validPayload(Student $student, array $overrides = []): array
    {
        return array_merge([
            'email' => $student->email,
            'phone' => $student->phone,
            'address' => $student->address,
            'preferred_contact_method' => 'email',
            'emergency_contact_name' => '',
            'emergency_contact_phone' => '',
        ], $overrides);
    }

    // TC_PF_01 (PF01): Không lộ hồ sơ sinh viên khác qua query student_code
    public function test_tc_pf_01_cannot_view_other_student_profile_via_student_code(): void
    {
        [$userA, $studentA] = $this->createStudentUser(['student_code' => 'SV10001']);
        [, $studentB] = $this->createStudentUser(['student_code' => 'SV10002']);

        $response = $this->actingAs($userA)->get(route('profile.edit', [
            'student_code' => $studentB->student_code,
        ]));

        $response->assertOk();
        $response->assertSee($studentA->student_code);
        $response->assertDontSee($studentB->student_code);
    }

    // TC_PF_02 (PF02): Không thể sửa các trường chỉ đọc qua request PATCH
    public function test_tc_pf_02_readonly_fields_cannot_be_updated(): void
    {
        [$user, $student] = $this->createStudentUser(['student_code' => 'SV10003']);
        $originalCode = $student->student_code;
        $originalName = $student->full_name;
        $originalDept = $student->department;
        $originalBalance = $student->credit_balance;

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'student_code' => 'FAKE_CODE',
                'full_name' => 'Hacker Name',
                'department' => 'Fake Dept',
                'credit_balance' => 0,
            ]));

        $response->assertSessionHas('success');
        $student->refresh();
        $this->assertSame($originalCode, $student->student_code);
        $this->assertSame($originalName, $student->full_name);
        $this->assertSame($originalDept, $student->department);
        $this->assertEquals($originalBalance, $student->credit_balance);
    }

    // TC_PF_03 (PF03): Cập nhật hợp lệ -> dữ liệu lưu & đồng bộ email tài khoản đăng nhập
    public function test_tc_pf_03_valid_update_persists_and_syncs_user_email(): void
    {
        [$user, $student] = $this->createStudentUser();
        $newEmail = 'updated_' . uniqid() . '@stl.test';

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'email' => $newEmail,
                'phone' => '0987654321',
                'address' => '456 Lê Lợi, TP.HCM',
                'preferred_contact_method' => 'phone',
                'emergency_contact_name' => 'Nguyễn Văn A',
                'emergency_contact_phone' => '0911222333',
            ]));

        $response->assertSessionHas('success');
        $student->refresh();
        $user->refresh();

        $this->assertSame($newEmail, $student->email);
        $this->assertSame($newEmail, $user->email);
        $this->assertSame('0987654321', $student->phone);
        $this->assertSame('456 Lê Lợi, TP.HCM', $student->address);
        $this->assertSame('phone', $student->preferred_contact_method);
        $this->assertSame('Nguyễn Văn A', $student->emergency_contact_name);
        $this->assertSame('0911222333', $student->emergency_contact_phone);
    }

    // TC_PF_04 (PF04): Email trùng sinh viên khác không phân biệt hoa/thường -> phải từ chối
    public function test_tc_pf_04_rejects_duplicate_email_case_insensitive(): void
    {
        [$userA, $studentA] = $this->createStudentUser();
        $this->createStudentUser([], ['email' => 'taken@stl.test']);

        $response = $this->actingAs($userA)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($studentA, [
                'email' => 'TAKEN@STL.TEST',
            ]));

        $response->assertSessionHasErrors('email');
        $this->assertNotSame('TAKEN@STL.TEST', $studentA->fresh()->email);
    }

    // TC_PF_05 (PF04): Email vượt biên 254 ký tự (255 ký tự) -> phải từ chối
    public function test_tc_pf_05_rejects_email_longer_than_254_chars(): void
    {
        [$user, $student] = $this->createStudentUser();
        $email255 = str_repeat('a', 246) . '@test.com'; // 255 ký tự

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'email' => $email255,
            ]));

        $response->assertSessionHasErrors('email');
    }

    // TC_PF_06 (PF05): SĐT 9 chữ số (biên dưới không hợp lệ) -> phải từ chối
    public function test_tc_pf_06_rejects_nine_digit_phone(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'phone' => '090123456', // 9 số
            ]));

        $response->assertSessionHasErrors('phone');
    }

    // TC_PF_07 (PF05): Chọn email và để trống SĐT -> hợp lệ
    public function test_tc_pf_07_allows_empty_phone_when_preferred_method_is_email(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'preferred_contact_method' => 'email',
                'phone' => '',
            ]));

        $response->assertSessionHas('success');
        $this->assertNull($student->fresh()->phone);
    }

    // TC_PF_08 (PF06): Chọn phone nhưng để trống SĐT -> phải từ chối
    public function test_tc_pf_08_requires_phone_when_preferred_method_is_phone(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'preferred_contact_method' => 'phone',
                'phone' => '',
            ]));

        $response->assertSessionHasErrors('phone');
    }

    // TC_PF_09 (PF07): Nhập tên liên hệ khẩn cấp nhưng thiếu SĐT -> phải từ chối
    public function test_tc_pf_09_rejects_emergency_contact_name_without_phone(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'emergency_contact_name' => 'Trần Thị B',
                'emergency_contact_phone' => '',
            ]));

        $response->assertSessionHasErrors('emergency_contact_phone');
    }

    // TC_PF_10 (PF07): Nhập SĐT liên hệ khẩn cấp nhưng thiếu tên -> phải từ chối
    public function test_tc_pf_10_rejects_emergency_contact_phone_without_name(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'emergency_contact_name' => '',
                'emergency_contact_phone' => '0912345678',
            ]));

        $response->assertSessionHasErrors('emergency_contact_name');
    }

    // TC_PF_11 (PF08): Địa chỉ 256 ký tự (vượt biên 255) -> phải từ chối
    public function test_tc_pf_11_rejects_address_over_255_chars(): void
    {
        [$user, $student] = $this->createStudentUser();

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'address' => str_repeat('x', 256),
            ]));

        $response->assertSessionHasErrors('address');
    }

    // TC_PF_12 (PF09): Atomic save - 1 trường sai thì không được lưu bất kỳ trường nào khác
    public function test_tc_pf_12_does_not_partially_update_when_any_field_is_invalid(): void
    {
        [$user, $student] = $this->createStudentUser(['address' => 'Địa chỉ cũ']);
        $originalEmail = $student->email;
        $originalAddress = $student->address;

        $response = $this->actingAs($user)
            ->from(route('profile.edit'))
            ->patch(route('profile.update'), $this->validPayload($student, [
                'email' => 'new_valid_' . uniqid() . '@stl.test',
                'address' => 'Địa chỉ mới không được lưu',
                'phone' => '12345', // sai định dạng
            ]));

        $response->assertSessionHasErrors('phone');
        $response->assertSessionMissing('success');

        $student->refresh();
        $this->assertSame($originalEmail, $student->email);
        $this->assertSame($originalAddress, $student->address);
    }
}