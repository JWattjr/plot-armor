/** StudioNet requires the estimated feeValue with ten times headroom. */
export function transactionFees<T>(quote: { distribution: T; feeValue: bigint }) {
  if (quote.feeValue < 0n) throw new Error('StudioNet returned an invalid fee estimate.');
  return { distribution: quote.distribution, feeValue: quote.feeValue * 10n };
}
