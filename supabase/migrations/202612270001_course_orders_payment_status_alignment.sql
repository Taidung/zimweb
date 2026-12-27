-- Align the payment_status rule with the values the application writes.
-- The first project had this changed by hand, so a fresh database rejected every new order.
ALTER TABLE public.course_orders
    DROP CONSTRAINT IF EXISTS course_orders_payment_status_check;

ALTER TABLE public.course_orders
    ADD CONSTRAINT course_orders_payment_status_check
    CHECK (payment_status IN (
        'PENDING', 'PENDING_MANUAL', 'AWAITING_PAYMENT', 'UNDER_REVIEW',
        'PAID', 'CONFIRMED', 'FAILED', 'PAYMENT_FAILED',
        'EXPIRED', 'CANCELLED', 'REFUNDED'
    ));
