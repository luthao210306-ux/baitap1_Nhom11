<?php

namespace Tests\Regression;

use App\Services\PrerequisiteChecker;
use PHPUnit\Framework\TestCase;

class PrerequisiteCheckerTest extends TestCase
{
    public function test_it_returns_no_missing_courses_when_all_prerequisites_are_passed(): void
    {
        $checker = new PrerequisiteChecker();

        $missing = $checker->missingCourseIds(
            [101, 102],
            [101, 102, 103]
        );

        $this->assertSame([], $missing);
        $this->assertTrue($checker->isSatisfied([101, 102], [101, 102, 103]));
    }

    public function test_it_returns_missing_course_ids(): void
    {
        $checker = new PrerequisiteChecker();

        $missing = $checker->missingCourseIds(
            [101, 102],
            [101]
        );

        $this->assertSame([102], $missing);
        $this->assertFalse($checker->isSatisfied([101, 102], [101]));
    }

    public function test_it_accepts_empty_prerequisite_list(): void
    {
        $checker = new PrerequisiteChecker();

        $missing = $checker->missingCourseIds([], [101, 102]);

        $this->assertSame([], $missing);
        $this->assertTrue($checker->isSatisfied([], [101, 102]));
    }

    public function test_it_returns_unique_missing_course_ids_when_required_ids_are_duplicated(): void
    {
        $checker = new PrerequisiteChecker();

        $missing = $checker->missingCourseIds(
            [101, 102, 102, 103, 103],
            [101]
        );

        $this->assertSame([102, 103], $missing);
    }

    public function test_it_does_not_duplicate_passed_course_ids(): void
    {
        $checker = new PrerequisiteChecker();

        $missing = $checker->missingCourseIds(
            [101, 102],
            [101, 101, 101]
        );

        $this->assertSame([102], $missing);
    }
}