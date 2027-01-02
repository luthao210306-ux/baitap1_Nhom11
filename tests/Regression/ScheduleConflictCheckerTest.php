<?php

namespace Tests\Regression;

use App\Services\ScheduleConflictChecker;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class ScheduleConflictCheckerTest extends TestCase
{
    public static function conflictCases(): array
    {
        return [
            'empty registered schedule' => [
                [],
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
                false,
            ],
            'different weekday' => [
                [['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00']],
                ['weekday' => 3, 'start_time' => '09:00', 'end_time' => '11:00'],
                false,
            ],
            'same day without overlap' => [
                [['weekday' => 2, 'start_time' => '07:00', 'end_time' => '08:00']],
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '10:00'],
                false,
            ],
            'adjacent classes' => [
                [['weekday' => 2, 'start_time' => '07:00', 'end_time' => '09:00']],
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
                false,
            ],
            'partial overlap' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
                true,
            ],
            'candidate inside registered class' => [
                [['weekday' => 2, 'start_time' => '07:00', 'end_time' => '12:00']],
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
                true,
            ],
        ];
    }

    #[DataProvider('conflictCases')]
    public function test_it_detects_schedule_conflicts(
        array $registeredSlots,
        array $candidate,
        bool $expected
    ): void {
        $result = (new ScheduleConflictChecker)->hasConflict(
            $registeredSlots,
            $candidate
        );

        $this->assertSame($expected, $result);
    }

    public function test_it_rejects_invalid_time(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new ScheduleConflictChecker)->hasConflict(
            [],
            ['weekday' => 2, 'start_time' => '25:00', 'end_time' => '26:00']
        );
    }

    public function test_it_rejects_invalid_time_interval(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new ScheduleConflictChecker)->hasConflict(
            [],
            ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '09:00']
        );
    }
}
