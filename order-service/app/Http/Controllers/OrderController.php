<?php
namespace App\Http\Controllers;

use App\Models\Order;
use App\Models\OrderItem;
use App\Models\Reservation;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;

class OrderController extends Controller
{
    public function storeOrder(Request $request)
    {
        $validated = $request->validate([
            'customer_name' => 'required|string',
            'items' => 'required|array',
            'items.*.menu_id' => 'required|integer',
            'items.*.quantity' => 'required|integer',
            'items.*.price' => 'required|numeric',
        ]);

        $order = Order::create([
            'customer_name' => $validated['customer_name'],
            'total_amount' => collect($validated['items'])->sum(fn($i) => $i['quantity'] * $i['price']),
        ]);

        foreach ($validated['items'] as $item) {
            $order->items()->create($item);
        }

        // Dispatch job to rabbitmq queue 'order_stock_queue'
        // Since we don't have the Menu model here, we dispatch a generic job or publish directly.
        // We can just use Laravel's Queue directly.
        dispatch(new \App\Jobs\OrderStockJob(['items' => $validated['items']]))->onQueue('order_stock_queue');

        // Also notify notification service
        dispatch(new \App\Jobs\NotificationJob([
            'type' => 'order',
            'customer_name' => $order->customer_name,
            'message' => 'Your order has been placed successfully.'
        ]))->onQueue('notification_queue');

        return response()->json($order->load('items'), 201);
    }

    public function storeReservation(Request $request)
    {
        $validated = $request->validate([
            'customer_name' => 'required|string',
            'table_number' => 'required|integer',
            'reservation_time' => 'required|date',
        ]);

        $res = Reservation::create($validated);

        dispatch(new \App\Jobs\NotificationJob([
            'type' => 'reservation',
            'customer_name' => $res->customer_name,
            'message' => 'Table reserved successfully.'
        ]))->onQueue('notification_queue');

        return response()->json($res, 201);
    }
}
