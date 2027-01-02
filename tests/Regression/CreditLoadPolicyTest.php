<?php

namespace Tests\Regression;

use App\Services\CreditLoadPolicy;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class CreditLoadPolicyTest extends TestCase
{
    public static function creditCases(): array
    {
        return [
            'under credit limit' => [28, 1, true, null, 29],
            'exactly at credit limit' => [29, 1, true, null, 30],
            'exceeds credit limit' => [30, 1, false, 'REG_CREDIT_LIMIT', 31],
            'exceeds by multiple credits' => [28, 5, false, 'REG_CREDIT_LIMIT', 33],
            'negative current credits' => [-1, 3, false, 'REG_CREDIT_INPUT', 2],
            'zero requested credits' => [12, 0, false, 'REG_CREDIT_INPUT', 12],
        ];
    }

    #[DataProvider('creditCases')]
    public function test_it_evaluates_credit_cases(
        int $current,
        int $requested,
        bool $allowed,
        ?string $code,
        int $total
    ): void {
        $result = (new CreditLoadPolicy)->evaluate($current, $requested);

        $this->assertSame($allowed, $result['allowed']);
        $this->assertSame($code, $result['code']);
        $this->assertSame($current, $result['current_credits']);
        $this->assertSame($requested, $result['requested_credits']);
        $this->assertSame($total, $result['total_credits']);
        $this->assertSame(30, $result['max_credits']);
    }
}
