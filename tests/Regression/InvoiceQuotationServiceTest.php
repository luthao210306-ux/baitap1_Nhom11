<?php

namespace Tests\Regression;

use App\Services\InstallmentCalculator;
use App\Services\InvoiceQuotationService;
use App\Services\TuitionCalculator;
use PHPUnit\Framework\TestCase;

class InvoiceQuotationServiceTest extends TestCase
{
    private function createService(): InvoiceQuotationService
    {
        return new InvoiceQuotationService(
            new TuitionCalculator(),
            new InstallmentCalculator(),
        );
    }

    public function test_it_calculates_tuition_without_credit_balance(): void
    {
        $result = $this->createService()->quote(10);

        $this->assertSame(4_500_000, $result['base']);
        $this->assertSame(0, $result['creditBalance']);
        $this->assertSame(4_500_000, $result['total']);
        $this->assertSame([4_500_000], $result['installments']);
    }

    public function test_it_applies_credit_balance_and_splits_into_installments(): void
    {
        $result = $this->createService()->quote(12, 100_000, 3);

        $this->assertSame(5_400_000, $result['base']);
        $this->assertSame(100_000, $result['creditBalance']);
        $this->assertSame(5_300_000, $result['total']);
        $this->assertSame(
            [1_766_667, 1_766_667, 1_766_666],
            $result['installments'],
        );
        $this->assertSame(
            $result['total'],
            array_sum($result['installments']),
        );
    }

    public function test_it_returns_zero_installments_when_total_is_zero(): void
    {
        $result = $this->createService()->quote(0, 0, 3);

        $this->assertSame(0, $result['base']);
        $this->assertSame(0, $result['total']);
        $this->assertSame([0, 0, 0], $result['installments']);
    }

    public function test_it_keeps_installment_total_equal_to_tuition_total(): void
    {
        $result = $this->createService()->quote(15, 250_000, 4);

        $this->assertSame(
            $result['total'],
            array_sum($result['installments']),
        );
        $this->assertCount(4, $result['installments']);
    }

    public function test_it_supports_a_single_installment(): void
    {
        $result = $this->createService()->quote(4, 0, 1);

        $this->assertSame(1_800_000, $result['total']);
        $this->assertSame([1_800_000], $result['installments']);
    }

    public function test_it_does_not_create_negative_tuition_when_balance_exceeds_base(): void
    {
        $result = $this->createService()->quote(2, 2_000_000, 3);

        $this->assertSame(900_000, $result['base']);
        $this->assertSame(2_000_000, $result['creditBalance']);
        $this->assertSame(0, $result['total']);
        $this->assertSame([0, 0, 0], $result['installments']);
    }

    public function test_it_splits_uneven_amounts_without_losing_remainder(): void
    {
        $result = $this->createService()->quote(1, 0, 3);

        $this->assertSame(450_000, $result['total']);
        $this->assertSame([150_000, 150_000, 150_000], $result['installments']);
        $this->assertSame(
            $result['total'],
            array_sum($result['installments']),
        );
    }
}
