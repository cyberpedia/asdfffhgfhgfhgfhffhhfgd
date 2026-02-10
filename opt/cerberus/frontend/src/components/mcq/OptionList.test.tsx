import { fireEvent, render, screen } from '@testing-library/react';
import { OptionList } from '@/components/mcq/OptionList';

describe('OptionList', () => {
  it('handles single-select option behavior', () => {
    let selected: string[] = [];
    render(
      <OptionList
        options={[{ id: 'a', text: 'Option A' }, { id: 'b', text: 'Option B' }]}
        selected={selected}
        allowMultiple={false}
        onChange={(next) => { selected = next; }}
      />
    );

    fireEvent.click(screen.getByLabelText('Option 1: Option A'));
    expect(selected).toEqual(['a']);

    fireEvent.click(screen.getByLabelText('Option 2: Option B'));
    expect(selected).toEqual(['b']);
  });

  it('handles multi-select option behavior', () => {
    let selected: string[] = [];
    const { rerender } = render(
      <OptionList
        options={[{ id: 'a', text: 'Option A' }, { id: 'b', text: 'Option B' }]}
        selected={selected}
        allowMultiple
        onChange={(next) => { selected = next; }}
      />
    );

    fireEvent.click(screen.getByLabelText('Option 1: Option A'));
    rerender(
      <OptionList
        options={[{ id: 'a', text: 'Option A' }, { id: 'b', text: 'Option B' }]}
        selected={selected}
        allowMultiple
        onChange={(next) => { selected = next; }}
      />
    );
    fireEvent.click(screen.getByLabelText('Option 2: Option B'));
    expect(selected).toEqual(['a', 'b']);
  });
});
