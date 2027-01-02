<?php

namespace Tests\Regression;

use App\Services\InstallmentCalculator;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class InstallmentCalculatorTest extends TestCase
{
    public static function installmentCases(): array
    {
        return [
            'even division' => [1_200_000, 3, [400_000, 400_000, 400_000]],
            'one installment' => [1_000_000, 1, [1_000_000]],
            'uneven division' => [1_000_000, 3, [333_334, 333_333, 333_333]],
            'zero total' => [0, 3, [0, 0, 0]],
            'maximum installments' => [
                1_200_000,
                12,
                array_fill(0, 12, 100_000),
            ],
        ];
    }

    #[DataProvider('installmentCases')]
    public function test_it_splits_the_total_exactly(
        int $total,
        int $parts,
        array $expected
    ): void {
        $result = (new InstallmentCalculator)->split($total, $parts);

        $this->assertSame($expected, $result);
        $this->assertSame($total, array_sum($result));
    }

    public function test_it_rejects_zero_installments(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(1_000_000, 0);
    }

    public function test_it_rejects_more_than_twelve_installments(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(1_000_000, 13);
    }

    public function test_it_rejects_negative_total(): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split(-100_000, 3);
    }
}
