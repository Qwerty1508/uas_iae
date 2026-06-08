<?php
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\OrderController;

Route::post('/orders', [OrderController::class, 'storeOrder']);
Route::post('/reservations', [OrderController::class, 'storeReservation']);
