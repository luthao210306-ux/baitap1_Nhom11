<?php

namespace Tests\Regression;

use App\Services\CreditLoadPolicy;
use App\Services\PrerequisiteChecker;
use App\Services\RegistrationEligibilityService;
use App\Services\ScheduleConflictChecker;
use PHPUnit\Framework\TestCase;
use Tests\Support\Stubs\CourseResultProviderStub;

class RegistrationEligibilityServiceTest extends TestCase
{
    private function createService(array $passedCourseIds = []): RegistrationEligibilityService
    {
        return new RegistrationEligibilityService(
            new CreditLoadPolicy(),
            new ScheduleConflictChecker(),
            new PrerequisiteChecker(),
            new CourseResultProviderStub($passedCourseIds),
        );
    }

    public function test_it_allows_registration_when_all_conditions_are_valid(): void
    {
        $service = $this->createService([101, 102]);

        $result = $service->evaluate(
            1001,
            12,
            3,
            [
                [
                    'weekday' => 2,
                    'start_time' => '07:00',
                    'end_time' => '09:00',
                ],
            ],
            [
                'weekday' => 3,
                'start_time' => '07:00',
                'end_time' => '09:00',
            ],
            [101, 102],
        );

        $this->assertSame(true, $result['allowed']);
        $this->assertSame(null, $result['code']);
        $this->assertSame(15, $result['details']['total_credits']);
        $this->assertSame(30, $result['details']['max_credits']);
    }

    public function test_it_rejects_registration_when_credit_limit_is_exceeded(): void
    {
        $service = $this->createService([101]);

        $result = $service->evaluate(
            1001,
            28,
            5,
            [],
            [
                'weekday' => 2,
                'start_time' => '07:00',
                'end_time' => '09:00',
            ],
            [],
        );

        $this->assertSame(false, $result['allowed']);
        $this->assertSame('REG_CREDIT_LIMIT', $result['code']);
        $this->assertSame(33, $result['details']['total_credits']);
    }

    public function test_it_rejects_registration_when_schedule_conflicts(): void
    {
        $service = $this->createService([]);

        $result = $service->evaluate(
            1001,
            12,
            3,
            [
                [
                    'weekday' => 2,
                    'start_time' => '07:00',
                    'end_time' => '09:00',
                ],
            ],
            [
                'weekday' => 2,
                'start_time' => '08:00',
                'end_time' => '10:00',
            ],
            [],
        );

        $this->assertSame(false, $result['allowed']);
        $this->assertSame('REG_SCHEDULE_CONFLICT', $result['code']);
    }

    public function test_it_rejects_registration_when_prerequisites_are_missing(): void
    {
        $service = $this->createService([101]);

        $result = $service->evaluate(
            1001,
            12,
            3,
            [],
            [
                'weekday' => 2,
                'start_time' => '07:00',
                'end_time' => '09:00',
            ],
            [101, 102],
        );

        $this->assertSame(false, $result['allowed']);
        $this->assertSame('REG_PREREQUISITE', $result['code']);
        $this->assertSame([102], $result['details']['missing_course_ids']);
    }

    public function test_it_allows_registration_when_no_prerequisites_are_required(): void
    {
        $service = $this->createService([]);

        $result = $service->evaluate(
            1001,
            12,
            3,
            [],
            [
                'weekday' => 2,
                'start_time' => '07:00',
                'end_time' => '09:00',
            ],
        );

        $this->assertSame(true, $result['allowed']);
        $this->assertSame(null, $result['code']);
    }
}
