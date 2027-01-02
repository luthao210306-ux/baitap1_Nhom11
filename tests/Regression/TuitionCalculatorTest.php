<?php

namespace Tests\Regression;

use App\Services\TuitionCalculator;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class TuitionCalculatorTest extends TestCase
{
    public static function tuitionCases(): array
    {
        return [
            'ordinary tuition' => [4, 0, 1_800_000, 0, 1_800_000],
            'ordinary tuition with credit balance' => [4, 100_000, 1_800_000, 100_000, 1_700_000],
            'negative credits are treated as zero' => [-2, 0, 0, 0, 0],
            'negative credit balance is treated as zero' => [4, -100_000, 1_800_000, 0, 1_800_000],
            'credit balance exceeds tuition' => [2, 2_000_000, 900_000, 2_000_000, 0],
            'zero credits' => [0, 0, 0, 0, 0],
        ];
    }

    #[DataProvider('tuitionCases')]
    public function test_it_calculates_tuition_correctly(
        int $credits,
        int $creditBalance,
        int $expectedBase,
        int $expectedBalance,
        int $expectedTotal
    ): void {
        $result = (new TuitionCalculator)->calculate($credits, $creditBalance);

        $this->assertSame($expectedBase, $result['base']);
        $this->assertSame($expectedBalance, $result['creditBalance']);
        $this->assertSame($expectedTotal, $result['total']);
    }
}
