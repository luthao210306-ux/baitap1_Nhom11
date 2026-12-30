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
        $service = $this->createService();

        $result = $service->quote(10);

        $this->assertSame(4500000, $result['base']);
        $this->assertSame(0, $result['creditBalance']);
        $this->assertSame(4500000, $result['total']);
        $this->assertSame([4500000], $result['installments']);
    }

    public function test_it_applies_credit_balance_and_splits_into_installments(): void
    {
        $service = $this->createService();

        $result = $service->quote(12, 100000, 3);

        $this->assertSame(5400000, $result['base']);
        $this->assertSame(100000, $result['creditBalance']);
        $this->assertSame(5300000, $result['total']);
        $this->assertSame(
            [1766667, 1766667, 1766666],
            $result['installments'],
        );

        $this->assertSame(
            $result['total'],
            array_sum($result['installments']),
        );
    }

    public function test_it_returns_zero_installments_when_total_is_zero(): void
    {
        $service = $this->createService();

        $result = $service->quote(0, 0, 3);

        $this->assertSame(0, $result['base']);
        $this->assertSame(0, $result['total']);
        $this->assertSame([0, 0, 0], $result['installments']);
    }

    public function test_it_keeps_installment_total_equal_to_tuition_total(): void
    {
        $service = $this->createService();

        $result = $service->quote(15, 250000, 4);

        $this->assertSame(
            $result['total'],
            array_sum($result['installments']),
        );

        $this->assertCount(4, $result['installments']);
    }
}
